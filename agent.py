import pathlib
from typing import Any

from flatten_json import unflatten_list
from google.adk.agents.llm_agent import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools import FunctionTool
from google.adk.tools.skill_toolset import SkillToolset

a2ui_surface_update_json_creator = load_skill_from_dir(
    pathlib.Path(__file__).parent / "skills" / "a2ui-json-creator"
)

skill_toolset = SkillToolset(
    skills=[
        a2ui_surface_update_json_creator
    ]
)


def unflatten_json(json_dict: dict[str, Any]):
    print("[Tool] Unflattening JSON: ", json_dict)
    return unflatten_list(json_dict)


root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='A helpful assistant that generates valid a2ui json when the user asks a question that requires rendering components.',
    instruction='Generate a valid A2UI JSON when the user\'s query requires answering with UI components such as tables, lists, cards or forms, etc. otherwise respond with regular text messages',
    tools=[skill_toolset, FunctionTool(func=unflatten_json)],
)
