import os
import json
import re
from datetime import datetime
from ai_research_swarm.agents.scouts import GitHubScout, ArxivScout, NewsScout, XScout
from ai_research_swarm.agents.scoring_agent import ScoringAgent
from ai_research_swarm.agents.analyst import Analyst
from ai_research_swarm.agents.editor import EditorAgent
from ai_research_swarm.agents.content_creator import ContentCreatorAgent
from ai_research_swarm.agents.judge import JudgeAgent
from ai_research_swarm.agents.status_agent import StatusAgent
from ai_research_swarm.agents.emailer import Emailer
from ai_research_swarm.config import OUTPUT_DIR
from ai_research_swarm.utils.persistence import ContentDatabase

def slugify(text):
    text = text.lower()
    return re.sub(r'[^a-z0-9]+', '-', text).strip('-')

def run_discovery():
    """Run Scouts and Scoring, saving new items to DB."""
    print("=== Running Discovery Phase ===")
    db = ContentDatabase()
    
    # 1. Initialize Agents
    scouts = [GitHubScout(), ArxivScout(), NewsScout(), XScout()]
    scorer = ScoringAgent()
    
    # 2. Collection
    candidates = []
    for scout in scouts:
        try:
            candidates.extend(scout.run())
        except Exception as e:
            print(f"Error running {scout.name}: {e}")
            
    # Filter out already processed items
    new_candidates = [c for c in candidates if not db.is_processed(c.get('url'))]
    print(f"Found {len(candidates)} items, {len(new_candidates)} are new.")
    
    if not new_candidates:
        return []

    # 3. Selection (Score all new candidates)
    # We pass all to scorer to get scores, but we save ALL that have a decent score?
    # Or just save the top ones? Let's save top 5 for user review.
    scored_items = scorer.run(new_candidates) # Scorer returns top 2 usually, let's assume it returns list
    
    # If scorer returns only top 2, we might want to adjust scorer to return more or just save those.
    # For now, let's save whatever scorer returns.
    
    count = 0
    for item in scored_items:
        if db.add_item(item):
            count += 1
            
    print(f"Added {count} new items to database.")
    return scored_items

def run_processing(item):
    """Run Deep Research and Drafting for a single item."""
    print(f"\n--- Processing: {item.get('title')} ---")
    
    analyst = Analyst()
    editor = EditorAgent()
    creator = ContentCreatorAgent()
    judge_academic = JudgeAgent("Academic")
    judge_viral = JudgeAgent("Viral")
    status_agent = StatusAgent()
    
    # Create Output Dir
    slug = slugify(item.get('title', 'untitled'))
    date_str = datetime.now().strftime("%Y-%m-%d")
    item_output_dir = os.path.join(OUTPUT_DIR, f"{date_str}_{slug}")
    os.makedirs(item_output_dir, exist_ok=True)
    
    # A. Deep Research
    analysis = analyst.run({**item, "summary": item.get('description'), "full_text": ""})
    
    # B. Content Plan
    plan = editor.run(item)
    
    # C. Draft Content
    content_assets = creator.run(plan, analysis)
    
    # D. QA
    critique_academic = judge_academic.run(content_assets)
    critique_viral = judge_viral.run(content_assets)
    
    # Save Artifacts
    with open(os.path.join(item_output_dir, "metadata.json"), "w") as f:
        json.dump(item, f, indent=2)
        
    with open(os.path.join(item_output_dir, "deep_dissection.md"), "w") as f:
        f.write(content_assets.get("blog_content", ""))
        
    with open(os.path.join(item_output_dir, "critiques.md"), "w") as f:
        f.write(f"# Academic Critique\n{critique_academic}\n\n# Viral Critique\n{critique_viral}")

    # Prepare Drafts
    blog_content = content_assets.get("blog_content", "")
    hook = plan.get("layman_hook", "")
    
    # Medium Draft
    medium_draft = f"# {item.get('title')}\n## {hook[:140]}\n\n{blog_content}\n"
    with open(os.path.join(item_output_dir, "DRAFT_MEDIUM.md"), "w") as f:
        f.write(medium_draft)

    # Substack Draft
    substack_draft = f"# {item.get('title')}\n**Subtitle:** {hook[:140]}\n\n{blog_content}\n\n---\n*Originally published on Medium.*\n"
    with open(os.path.join(item_output_dir, "DRAFT_SUBSTACK.md"), "w") as f:
        f.write(substack_draft)

    # LinkedIn Draft
    linkedin_draft = f"🚀 {item.get('title')}\n\n{hook}\n\nHere's a deep dive into the architecture and code:\n[Link to Medium/Substack]\n\n#AI #MachineLearning #DeepLearning #Engineering\n"
    with open(os.path.join(item_output_dir, "DRAFT_LINKEDIN.md"), "w") as f:
        f.write(linkedin_draft)

    print(f"Drafts saved to {item_output_dir}")

    # F. Status Check
    return status_agent.run(item_output_dir)

def main():
    # Default behavior: Run Discovery then Process Confirmed items?
    # Or just run full pipeline?
    # For backward compatibility with monitor.py, we should probably run full pipeline 
    # BUT now we have a UI. 
    # Let's make main() run the "Auto-Pilot" mode: Discovery -> Auto-Confirm Top 2 -> Process
    
    print("=== Starting Swarm 2.0 (Auto-Pilot) ===")
    
    # 1. Discovery
    run_discovery()
    
    # 2. Process CONFIRMED items (or auto-pick new ones if we want full autonomy)
    # For now, let's just process items that are marked CONFIRMED in DB
    db = ContentDatabase()
    confirmed_items = db.get_items(status="CONFIRMED")
    
    if not confirmed_items:
        print("No CONFIRMED items to process. Use Dashboard to confirm items.")
        return

    run_report = []
    emailer = Emailer()

    for item in confirmed_items:
        status = run_processing(item)
        run_report.append({"title": item.get("title"), "status": status})
        # Update status to PUBLISHED
        db.update_status(item.get("title"), "PUBLISHED")

    print("\n=== Run Complete ===")
    if run_report:
        emailer.send_notification(
            subject=f"Swarm 2.0 Report: {len(run_report)} Items Processed",
            body=json.dumps(run_report, indent=2)
        )

if __name__ == "__main__":
    main()
