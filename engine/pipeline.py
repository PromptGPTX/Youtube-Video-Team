#!/usr/bin/env python3
"""
Content Production Engine — Main Pipeline Orchestrator
Runs the 16-agent production pipeline in dependency order.
"""

import json
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional

ROOT = Path(__file__).parent.parent
STATE_DIR = ROOT / "output" / "state"


# Agent definitions with their order and dependencies
AGENTS = [
    {
        "id": "orchestrator",
        "name": "Orchestrator",
        "script": "agents/orchestrator.md",
        "phase": "planning",
        "deps": [],
    },
    {
        "id": "topic_researcher",
        "name": "Topic Researcher",
        "script": "agents/topic-researcher.md",
        "phase": "research",
        "deps": ["orchestrator"],
    },
    {
        "id": "researcher",
        "name": "Deep Researcher",
        "script": "agents/researcher.md",
        "phase": "research",
        "deps": ["orchestrator"],
    },
    {
        "id": "seo_strategist",
        "name": "SEO Strategist",
        "script": "agents/seo-strategist.md",
        "phase": "research",
        "deps": ["topic_researcher"],
    },
    {
        "id": "scriptwriter",
        "name": "Scriptwriter",
        "script": "agents/scriptwriter.md",
        "phase": "writing",
        "deps": ["topic_researcher", "seo_strategist"],
    },
    {
        "id": "seo_editor",
        "name": "SEO Editor",
        "script": "agents/seo-editor.md",
        "phase": "writing",
        "deps": ["scriptwriter"],
    },
    {
        "id": "voice_manager",
        "name": "Voice Manager",
        "script": "agents/voice-manager.md",
        "phase": "production",
        "deps": ["scriptwriter"],
    },
    {
        "id": "visual_asset_creator",
        "name": "Visual Asset Creator",
        "script": "agents/visual-asset-creator.md",
        "phase": "production",
        "deps": ["scriptwriter"],
    },
    {
        "id": "graphic_designer",
        "name": "Graphic Designer",
        "script": "agents/graphic-designer.md",
        "phase": "production",
        "deps": ["visual_asset_creator"],
    },
    {
        "id": "thumbnail_designer",
        "name": "Thumbnail Designer",
        "script": "agents/thumbnail-designer.md",
        "phase": "production",
        "deps": ["visual_asset_creator"],
    },
    {
        "id": "music_supervisor",
        "name": "Music Supervisor",
        "script": "agents/music-supervisor.md",
        "phase": "production",
        "deps": ["scriptwriter"],
    },
    {
        "id": "captioner",
        "name": "Captioner",
        "script": "agents/captioner.md",
        "phase": "post",
        "deps": ["voice_manager", "scriptwriter"],
    },
    {
        "id": "editor",
        "name": "Editor",
        "script": "agents/editor.md",
        "phase": "post",
        "deps": ["voice_manager", "visual_asset_creator", "graphic_designer", "captioner"],
    },
    {
        "id": "quality_reviewer",
        "name": "Quality Reviewer",
        "script": "agents/quality-reviewer.md",
        "phase": "qa",
        "deps": ["editor"],
    },
    {
        "id": "publisher",
        "name": "Publisher",
        "script": "agents/publisher.md",
        "phase": "delivery",
        "deps": ["quality_reviewer"],
    },
    {
        "id": "analytics_advisor",
        "name": "Analytics Advisor",
        "script": "agents/analytics-advisor.md",
        "phase": "delivery",
        "deps": ["publisher"],
    },
]

# Optional agents (translation)
OPTIONAL_AGENTS = [
    {
        "id": "translation_manager",
        "name": "Translation Manager",
        "script": "agents/translation-manager.md",
        "phase": "localization",
        "deps": ["publisher"],
    },
    {
        "id": "style_librarian",
        "name": "Style Librarian",
        "script": "agents/style-librarian.md",
        "phase": "library",
        "deps": [],
    },
]


class PipelineState:
    """Manages pipeline state persistence."""

    def __init__(self, job_dir: Path):
        self.job_dir = job_dir
        self.state_dir = job_dir / "state"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.state_dir / "pipeline_state.json"
        self.log_file = self.state_dir / "pipeline.log"

    def load(self) -> Dict[str, Any]:
        if self.state_file.exists():
            with open(self.state_file) as f:
                return json.load(f)
        return {}

    def save(self, state: Dict[str, Any]):
        with open(self.state_file, "w") as f:
            json.dump(state, f, indent=2)

    def log(self, message: str):
        timestamp = time.strftime("%H:%M:%S")
        entry = f"[{timestamp}] {message}"
        print(entry)
        with open(self.log_file, "a") as f:
            f.write(entry + "\n")


def run_agent(agent: Dict[str, Any], config: Dict[str, Any], state: PipelineState) -> bool:
    """
    Run a single agent. Returns True on success.
    In production, this would invoke the agent via the agent runtime.
    For now, it simulates the agent work and creates expected outputs.
    """
    agent_id = agent["id"]
    state.log(f"🤖 Running {agent['name']}...")

    # Check dependencies
    completed = state.load().get("completed", [])
    for dep in agent["deps"]:
        if dep not in completed:
            state.log(f"   ⏳ Waiting for dependency: {dep}")
            return False

    # Simulate agent work (in reality, this calls the agent)
    # Create agent output directory
    agent_out = state.job_dir / "agents" / agent_id
    agent_out.mkdir(parents=True, exist_ok=True)

    # Each agent writes its output to state
    state_data = state.load()
    state_data.setdefault("agent_outputs", {})[agent_id] = {
        "status": "completed",
        "timestamp": time.time(),
        "output_dir": str(agent_out),
    }
    state_data.setdefault("completed", []).append(agent_id)
    state.save(state_data)

    state.log(f"   ✅ {agent['name']} completed")
    return True


def run_pipeline(config: Dict[str, Any], job_dir: Path) -> Dict[str, Any]:
    """
    Execute the full production pipeline.
    Returns final state.
    """
    state = PipelineState(job_dir)

    # Initialize state
    init_state = {
        "job_id": job_dir.name,
        "config": config,
        "started_at": time.time(),
        "completed": [],
        "agent_outputs": {},
        "status": "running",
    }
    state.save(init_state)
    state.log(f"🚀 Starting pipeline for: {config['topic']}")
    state.log(f"   Format: {config['format']} | Style: {config['style']} | Voice: {config['voice_mode']}")

    # Load style
    with open(config["style_file"]) as f:
        style = json.load(f)
    state_data = state.load()
    state_data["style"] = style
    state.save(state_data)

    all_agents = AGENTS + OPTIONAL_AGENTS

    # Run agents in topological order (phases)
    phases = {}
    for a in all_agents:
        phases.setdefault(a["phase"], []).append(a)

    phase_order = [
        "planning", "research", "writing", "production",
        "post", "qa", "delivery", "localization", "library"
    ]

    for phase_name in phase_order:
        if phase_name not in phases:
            continue
        state.log(f"\n📦 Phase: {phase_name.upper()}")

        phase_agents = phases[phase_name]
        # Run agents in this phase (could parallelize independent ones)
        for agent in phase_agents:
            # For optional agents, check if needed
            if agent in OPTIONAL_AGENTS:
                # Only run translation if multi-language requested
                if agent["id"] == "translation_manager":
                    if not config.get("translate_to"):
                        state.log(f"   ⏭️  Skipping {agent['name']} (not requested)")
                        continue
                # Style librarian runs on demand
                if agent["id"] == "style_librarian":
                    state.log(f"   ⏭️  Skipping {agent['name']} (on-demand)")
                    continue

            max_retries = 3
            for attempt in range(max_retries):
                success = run_agent(agent, config, state)
                if success:
                    break
                if attempt < max_retries - 1:
                    state.log(f"   🔄 Retrying {agent['name']} (attempt {attempt + 2})")
                    time.sleep(2)
                else:
                    state.log(f"   ❌ {agent['name']} failed after {max_retries} attempts")
                    state_data = state.load()
                    state_data["status"] = "failed"
                    state_data["failed_agent"] = agent["id"]
                    state.save(state_data)
                    return state_data

    # Finalize
    state_data = state.load()
    state_data["status"] = "completed"
    state_data["completed_at"] = time.time()
    state_data["duration_seconds"] = state_data["completed_at"] - state_data["started_at"]
    state.save(state_data)

    state.log(f"\n🎉 Pipeline completed in {state_data['duration_seconds']:.1f}s")
    state.log(f"   Output: {job_dir}/final/video.mp4")

    return state_data


def resume_pipeline(job_dir: Path) -> Dict[str, Any]:
    """Resume a pipeline from saved state."""
    state = PipelineState(job_dir)
    state_data = state.load()

    if state_data.get("status") == "completed":
        print("Pipeline already completed.")
        return state_data

    config = state_data.get("config", {})
    print(f"Resuming job {job_dir.name}...")
    return run_pipeline(config, job_dir)


def main():
    import argparse
    p = argparse.ArgumentParser(description="Run or resume production pipeline")
    p.add_argument("--job-dir", help="Job directory to resume")
    p.add_argument("--config", help="Config JSON for new run")
    args = p.parse_args()

    if args.job_dir:
        job_dir = Path(args.job_dir)
        resume_pipeline(job_dir)
    elif args.config:
        with open(args.config) as f:
            config = json.load(f)
        job_dir = ROOT / "output" / uuid.uuid4().hex[:8]
        job_dir.mkdir(parents=True, exist_ok=True)
        run_pipeline(config, job_dir)
    else:
        print("Use --job-dir to resume or --config for new run")
        sys.exit(1)


if __name__ == "__main__":
    main()