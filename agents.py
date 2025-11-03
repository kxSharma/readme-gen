from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from llm_providers import LLMProvider
from prompts import (
    FILE_SELECTION_PROMPT,
    FILE_SUMMARY_PROMPT, 
    README_GENERATION_PROMPT,
    REFINEMENT_PROMPT,
    QUALITY_CHECK_PROMPT
)

class Colors:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class AgentState(TypedDict):
    project_info: dict
    all_files: List[dict]
    selected_files: List[dict]
    file_summaries: List[str]
    readme_draft: str
    readme_final: str
    quality_score: int
    iteration: int

def file_selection_agent(state: AgentState) -> AgentState:
    print(f"\n{Colors.CYAN}step 1: picking files...{Colors.RESET}")
    
    llm = LLMProvider()
    
    files_list = "\n".join([
        f"- {f['path']} ({f['extension']}, {f['lines']} lines)"
        for f in state['all_files'][:50]
    ])
    
    prompt = FILE_SELECTION_PROMPT.format(
        project_name=state['project_info']['name'],
        total_files=len(state['all_files']),
        files_list=files_list
    )
    
    try:
        response = llm.call_llm(
            prompt,
            system_prompt="Look at the code and just pick the important files.",
            max_tokens=500,
            temperature=0.3
        )
        
        selected_paths = [line.strip() for line in response.split('\n') if line.strip()]
        
        picked = []
        for path in selected_paths[:20]:
            for file in state['all_files']:
                if path in file['path']:
                    picked.append(file)
                    break
        
        if len(picked) < 5:
            picked = state['all_files'][:15]
        
        state['selected_files'] = picked
        print(f"{Colors.GREEN}picked {len(picked)} files{Colors.RESET}")
    
    except Exception as e:
        print(f"{Colors.YELLOW}going with a simple default list{Colors.RESET}")
        state['selected_files'] = state['all_files'][:15]
    
    return state

def summarization_agent(state: AgentState) -> AgentState:
    print(f"\n{Colors.CYAN}step 2: reading files...{Colors.RESET}")
    
    llm = LLMProvider()
    summaries = []
    
    total = len(state['selected_files'])
    for i, file in enumerate(state['selected_files']):
        print(f"  {i+1}/{total} {file['path']}")
        
        prompt = FILE_SUMMARY_PROMPT.format(
            filepath=file['path'],
            extension=file['extension'],
            lines=file['lines'],
            content=file['content'][:8000]
        )
        
        try:
            summary = llm.call_llm(
                prompt,
                system_prompt="Read the code and say what it does in a few lines.",
                max_tokens=250,
                temperature=0.3
            )
            summaries.append(summary)
        except Exception as e:
            summaries.append(f"code file, about {file['lines']} lines")
    
    state['file_summaries'] = summaries
    return state

def readme_generation_agent(state: AgentState) -> AgentState:
    print(f"\n{Colors.CYAN}step 3: making README...{Colors.RESET}")
    
    llm = LLMProvider()
    
    txt = ""
    for i in range(len(state['selected_files'])):
        file = state['selected_files'][i]
        summary = state['file_summaries'][i]
        txt += f"{file['path']}:\n{summary}\n\n"
    
    languages = ", ".join(state['project_info']['languages'])
    
    prompt = README_GENERATION_PROMPT.format(
        name=state['project_info']['name'],
        total_files=state['project_info']['total_files'],
        code_files=state['project_info']['code_files'],
        languages=languages,
        file_summaries=txt
    )
    
    try:
        readme = llm.call_llm(
            prompt,
            system_prompt="Write a simple README from this info.",
            max_tokens=2500,
            temperature=0.4
        )
        state['readme_draft'] = readme
    except Exception as e:
        state['readme_draft'] = create_fallback_readme(state)
    
    return state

def refinement_agent(state: AgentState) -> AgentState:
    print(f"\n{Colors.CYAN}step 4: cleaning it up...{Colors.RESET}")
    
    llm = LLMProvider()
    
    prompt = REFINEMENT_PROMPT.format(readme_draft=state['readme_draft'])
    
    try:
        refined = llm.call_llm(
            prompt,
            system_prompt="Look over the README and make it clearer.",
            max_tokens=2500,
            temperature=0.3
        )
        
        if len(refined) > len(state['readme_draft']) * 0.8:
            state['readme_final'] = refined
            print(f"{Colors.GREEN}done{Colors.RESET}")
        else:
            state['readme_final'] = state['readme_draft']
    
    except Exception as e:
        state['readme_final'] = state['readme_draft']
    
    return state

def quality_check_agent(state: AgentState) -> AgentState:
    print(f"\n{Colors.CYAN}checking quality...{Colors.RESET}")
    
    llm = LLMProvider()
    
    prompt = QUALITY_CHECK_PROMPT.format(readme=state['readme_final'])
    
    try:
        response = llm.call_llm(
            prompt,
            system_prompt="Give a number from 1-10 for how good this README is.",
            max_tokens=100,
            temperature=0.2
        )
        
        score = 10
        for word in response.split():
            if word.isdigit():
                score = int(word)
                break
        
        state['quality_score'] = score
        
        if score >= 7:
            print(f"{Colors.GREEN}quality: {score}/10{Colors.RESET}")
        else:
            print(f"{Colors.YELLOW}quality: {score}/10{Colors.RESET}")
        
        if score < 7 and state['iteration'] < 2:
            state['iteration'] += 1
            print(f"{Colors.YELLOW}trying again (attempt {state['iteration']})...{Colors.RESET}")
            return state
    
    except:
        state['quality_score'] = 8
    
    return state

def should_refine_again(state: AgentState) -> str:
    if state['quality_score'] < 7 and state['iteration'] < 2:
        return "generate"
    return "end"

def create_fallback_readme(state):
    info = state['project_info']
    languages = ", ".join(info['languages'])
    
    readme = f"# {info['name']}\n\n"
    readme += "## Overview\n\n"
    readme += f"This project contains {info['code_files']} code files.\n\n"
    readme += "## Tech Stack\n\n"
    readme += f"Languages: {languages}\n\n"
    readme += "## Files\n\n"
    
    for i, (file, summary) in enumerate(zip(state['selected_files'][:10], state['file_summaries'][:10])):
        readme += f"**{file['path']}**\n{summary}\n\n"
    
    readme += "## Installation\n\nCheck project files for requirements.\n\n"
    readme += "## Usage\n\nSee documentation for details.\n"
    
    return readme

def create_agent_workflow():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("select", file_selection_agent)
    workflow.add_node("summarize", summarization_agent)
    workflow.add_node("generate", readme_generation_agent)
    workflow.add_node("refine", refinement_agent)
    workflow.add_node("quality", quality_check_agent)
    
    workflow.set_entry_point("select")
    
    workflow.add_edge("select", "summarize")
    workflow.add_edge("summarize", "generate")
    workflow.add_edge("generate", "refine")
    workflow.add_edge("refine", "quality")
    
    workflow.add_conditional_edges(
        "quality",
        should_refine_again,
        {
            "generate": "generate",
            "end": END
        }
    )
    
    return workflow.compile()

def run_agent_workflow(project_info, all_files):
    initial_state = {
        'project_info': project_info,
        'all_files': all_files,
        'selected_files': [],
        'file_summaries': [],
        'readme_draft': '',
        'readme_final': '',
        'quality_score': 0,
        'iteration': 0
    }
    
    workflow = create_agent_workflow()
    
    print(f"\n{Colors.BOLD}starting the workflow{Colors.RESET}")
    
    result = workflow.invoke(initial_state)
    
    return result['readme_final']
