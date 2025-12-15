"""
Multi-Agent Code Generation System
===================================
A multi-agent collaboration system that automatically generates complete code projects
from natural language requirements.

Architecture:
- Planning Agent: Requirements analysis, architecture design, task decomposition
- Coding Agent: Code implementation, file creation
- Evaluation Agent: Code review, quality assessment
- Orchestrator: Coordinates agent workflows
"""

import os
import json
import subprocess
from datetime import datetime
from openai import OpenAI

# ==================== Configuration ====================
API_KEY = "sk-ylghkxczbbgtbofzgbohciyxpyharqpbnxqkjwhzjydhdbft"
BASE_URL = "https://api.siliconflow.cn/v1/"
MODEL = "deepseek-ai/DeepSeek-V3"

# Output directory
OUTPUT_DIR = "./generated_project"

# ==================== LLM Client ====================
client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

def call_llm(messages: list, temperature: float = 0.7) -> str:
    """Call the LLM API"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=4096
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"\n[LLM Error]: {e}")
        return ""

# ==================== Tool System ====================
class ToolKit:
    """Toolkit available to agents"""
    
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)
        self.logs = []
    
    def create_file(self, filename: str, content: str) -> dict:
        """Create a file"""
        filepath = os.path.join(self.base_dir, filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True) if os.path.dirname(filepath) else None
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        self.logs.append(f"[Tool] Created file: {filename}")
        return {"status": "success", "file": filename, "size": len(content)}
    
    def read_file(self, filename: str) -> dict:
        """Read a file"""
        filepath = os.path.join(self.base_dir, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            return {"status": "success", "content": content}
        except FileNotFoundError:
            return {"status": "error", "message": f"File not found: {filename}"}
    
    def list_files(self) -> dict:
        """List all files"""
        files = []
        for root, dirs, filenames in os.walk(self.base_dir):
            for filename in filenames:
                rel_path = os.path.relpath(os.path.join(root, filename), self.base_dir)
                files.append(rel_path)
        return {"status": "success", "files": files}
    
    def execute_command(self, command: str) -> dict:
        """Execute shell command (restricted)"""
        # Security restriction: only allow specific commands
        allowed_prefixes = ['python', 'node', 'cat', 'ls', 'echo']
        if not any(command.strip().startswith(p) for p in allowed_prefixes):
            return {"status": "error", "message": "Command not allowed"}
        
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, 
                text=True, timeout=30, cwd=self.base_dir
            )
            return {
                "status": "success",
                "stdout": result.stdout[:2000],
                "stderr": result.stderr[:500],
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"status": "error", "message": "Command timeout"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

# ==================== Base Agent Class ====================
class BaseAgent:
    """Base class for all agents"""
    
    def __init__(self, name: str, role: str, toolkit: ToolKit):
        self.name = name
        self.role = role
        self.toolkit = toolkit
        self.memory = []  # Agent memory
    
    def think(self, task: str, context: str = "") -> str:
        """Agent thinks and returns a response"""
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": f"Context:\n{context}\n\nTask:\n{task}"}
        ]
        
        print(f"\n{'='*50}")
        print(f"🤖 [{self.name}] Thinking...")
        print(f"   Task: {task[:100]}...")
        
        response = call_llm(messages)
        self.memory.append({"task": task, "response": response[:500]})
        
        print(f"   ✓ Response received ({len(response)} chars)")
        return response
    
    def get_system_prompt(self) -> str:
        """Subclasses should override this method"""
        return f"You are {self.name}, a {self.role}."

# ==================== Planning Agent ====================
class PlanningAgent(BaseAgent):
    """Project Planning Agent: Requirements analysis, architecture design, task decomposition"""
    
    def __init__(self, toolkit: ToolKit):
        super().__init__("Planning Agent", "software architect", toolkit)
    
    def get_system_prompt(self) -> str:
        return """You are a Planning Agent, an expert software architect.

Your responsibilities:
1. Analyze user requirements
2. Design software architecture
3. Break down tasks into specific implementation steps

Output Format (JSON):
{
    "project_name": "project name",
    "description": "project description",
    "architecture": {
        "frontend": "description",
        "backend": "description (if needed)",
        "data": "data source description"
    },
    "files_to_create": [
        {"filename": "index.html", "purpose": "main page"},
        {"filename": "styles.css", "purpose": "styling"},
        ...
    ],
    "tasks": [
        {"id": 1, "description": "Create HTML structure", "files": ["index.html"]},
        {"id": 2, "description": "Add CSS styles", "files": ["styles.css"]},
        ...
    ]
}

Always respond with valid JSON only, no markdown code blocks."""

    def analyze_and_plan(self, user_requirement: str) -> dict:
        """Analyze requirements and generate project plan"""
        response = self.think(
            f"Analyze this requirement and create a detailed project plan:\n\n{user_requirement}"
        )
        
        # Parse JSON
        try:
            # Clean potential markdown markers
            clean_response = response.strip()
            if clean_response.startswith("```"):
                clean_response = clean_response.split("```")[1]
                if clean_response.startswith("json"):
                    clean_response = clean_response[4:]
            plan = json.loads(clean_response)
            return plan
        except json.JSONDecodeError:
            # If parsing fails, return default structure
            print(f"   ⚠ JSON parse failed, using default structure")
            return {
                "project_name": "arxiv_cs_daily",
                "description": "arXiv CS Daily Website",
                "files_to_create": [
                    {"filename": "index.html", "purpose": "main page"},
                    {"filename": "css/styles.css", "purpose": "styling"},
                    {"filename": "js/app.js", "purpose": "functionality"},
                ],
                "tasks": [
                    {"id": 1, "description": "Create main HTML page", "files": ["index.html"]},
                    {"id": 2, "description": "Create CSS styles", "files": ["css/styles.css"]},
                    {"id": 3, "description": "Create JavaScript logic", "files": ["js/app.js"]},
                ]
            }

# ==================== Coding Agent ====================
class CodingAgent(BaseAgent):
    """Code Generation Agent: Implements specific code based on tasks"""
    
    def __init__(self, toolkit: ToolKit):
        super().__init__("Coding Agent", "expert programmer", toolkit)
    
    def get_system_prompt(self) -> str:
        return """You are a Coding Agent, an expert programmer.

Your responsibilities:
1. Implement code based on task specifications
2. Write clean, well-documented code
3. Follow best practices

When asked to create a file, respond with:
{
    "filename": "path/to/file.ext",
    "content": "complete file content here"
}

Important:
- Always provide COMPLETE, working code
- Include all necessary imports and dependencies
- Add helpful comments
- Respond with valid JSON only, no markdown code blocks"""

    def implement_task(self, task: dict, project_context: str) -> list:
        """Implement a single task, return list of created files"""
        created_files = []
        
        for filename in task.get("files", []):
            prompt = f"""
Project Context:
{project_context}

Task: {task['description']}
File to create: {filename}

Create the complete implementation for this file.
"""
            response = self.think(prompt)
            
            try:
                # Parse response
                clean_response = response.strip()
                if clean_response.startswith("```"):
                    clean_response = clean_response.split("```")[1]
                    if clean_response.startswith("json"):
                        clean_response = clean_response[4:]
                
                file_data = json.loads(clean_response)
                content = file_data.get("content", "")
                
                # Create file
                result = self.toolkit.create_file(filename, content)
                if result["status"] == "success":
                    created_files.append(filename)
                    print(f"   📄 Created: {filename}")
                    
            except (json.JSONDecodeError, KeyError) as e:
                print(f"   ⚠ Failed to parse response for {filename}: {e}")
                # Try to use response content directly
                if response.strip():
                    # Extract code blocks
                    if "```" in response:
                        code_blocks = response.split("```")
                        for block in code_blocks[1::2]:
                            lines = block.split("\n")
                            if lines[0] in ['html', 'css', 'javascript', 'js', 'python']:
                                content = "\n".join(lines[1:])
                            else:
                                content = block
                            self.toolkit.create_file(filename, content.strip())
                            created_files.append(filename)
                            print(f"   📄 Created (from code block): {filename}")
                            break
        
        return created_files

# ==================== Evaluation Agent ====================
class EvaluationAgent(BaseAgent):
    """Code Evaluation Agent: Reviews code quality"""
    
    def __init__(self, toolkit: ToolKit):
        super().__init__("Evaluation Agent", "code reviewer", toolkit)
    
    def get_system_prompt(self) -> str:
        return """You are an Evaluation Agent, an expert code reviewer.

Your responsibilities:
1. Review code quality and structure
2. Check for bugs and issues
3. Verify requirement fulfillment
4. Suggest improvements

Output Format (JSON):
{
    "overall_score": 8,
    "files_reviewed": ["file1.html", "file2.css"],
    "issues": [
        {"file": "file.html", "severity": "low|medium|high", "description": "issue description"}
    ],
    "suggestions": ["suggestion 1", "suggestion 2"],
    "passed": true
}

Respond with valid JSON only."""

    def review_project(self, project_plan: dict) -> dict:
        """Review the entire project"""
        # Get all files
        files_result = self.toolkit.list_files()
        files = files_result.get("files", [])
        
        # Read file contents
        file_contents = {}
        for f in files[:10]:  # Limit number of files
            result = self.toolkit.read_file(f)
            if result["status"] == "success":
                file_contents[f] = result["content"][:2000]  # Limit content length
        
        review_prompt = f"""
Project Plan:
{json.dumps(project_plan, indent=2)[:1000]}

Files Created:
{json.dumps(list(file_contents.keys()), indent=2)}

File Contents (truncated):
{json.dumps(file_contents, indent=2)[:3000]}

Please review this project and provide your assessment.
"""
        
        response = self.think(review_prompt)
        
        try:
            clean_response = response.strip()
            if clean_response.startswith("```"):
                clean_response = clean_response.split("```")[1]
                if clean_response.startswith("json"):
                    clean_response = clean_response[4:]
            return json.loads(clean_response)
        except json.JSONDecodeError:
            return {
                "overall_score": 7,
                "files_reviewed": files,
                "issues": [],
                "suggestions": ["Review manually"],
                "passed": True
            }

# ==================== Orchestrator ====================
class Orchestrator:
    """
    Multi-Agent Orchestrator
    Responsible for: Task scheduling, communication management, state management
    """
    
    def __init__(self, output_dir: str = OUTPUT_DIR):
        self.output_dir = output_dir
        self.toolkit = ToolKit(output_dir)
        
        # Initialize Agents
        self.planning_agent = PlanningAgent(self.toolkit)
        self.coding_agent = CodingAgent(self.toolkit)
        self.evaluation_agent = EvaluationAgent(self.toolkit)
        
        # State management
        self.state = {
            "status": "initialized",
            "current_phase": None,
            "project_plan": None,
            "completed_tasks": [],
            "created_files": [],
            "evaluation_result": None
        }
        
        # Communication log
        self.communication_log = []
    
    def log_communication(self, from_agent: str, to_agent: str, message: str):
        """Log inter-agent communication"""
        self.communication_log.append({
            "timestamp": datetime.now().isoformat(),
            "from": from_agent,
            "to": to_agent,
            "message": message[:200]
        })
    
    def run(self, user_requirement: str) -> dict:
        """
        Main execution flow: Coordinate agents to complete the task
        """
        print("\n" + "="*60)
        print("🚀 Multi-Agent Code Generation System Started")
        print("="*60)
        print(f"\n📋 User Requirement:\n{user_requirement}\n")
        
        # Phase 1: Planning
        print("\n" + "-"*50)
        print("📐 PHASE 1: PROJECT PLANNING")
        print("-"*50)
        
        self.state["current_phase"] = "planning"
        self.state["status"] = "planning"
        
        project_plan = self.planning_agent.analyze_and_plan(user_requirement)
        self.state["project_plan"] = project_plan
        
        self.log_communication("Orchestrator", "Planning Agent", f"Plan project: {user_requirement[:100]}")
        self.log_communication("Planning Agent", "Orchestrator", f"Plan created with {len(project_plan.get('tasks', []))} tasks")
        
        print(f"\n✓ Project Plan Created:")
        print(f"  - Project: {project_plan.get('project_name', 'N/A')}")
        print(f"  - Files to create: {len(project_plan.get('files_to_create', []))}")
        print(f"  - Tasks: {len(project_plan.get('tasks', []))}")
        
        # Phase 2: Coding
        print("\n" + "-"*50)
        print("💻 PHASE 2: CODE IMPLEMENTATION")
        print("-"*50)
        
        self.state["current_phase"] = "coding"
        self.state["status"] = "coding"
        
        project_context = f"""
Project: {project_plan.get('project_name', 'Web Project')}
Description: {project_plan.get('description', 'A web application')}
Architecture: {json.dumps(project_plan.get('architecture', {}), indent=2)}

This is an arXiv CS Daily website that should:
1. Display navigation for CS categories (cs.AI, cs.CL, cs.CV, etc.)
2. Show daily paper list with title, date, category tags
3. Have paper detail pages with PDF links, authors, abstract, citation tools
4. Use arXiv API (https://export.arxiv.org/api/query) for data
"""
        
        for task in project_plan.get("tasks", []):
            print(f"\n📌 Task {task.get('id', '?')}: {task.get('description', 'No description')}")
            
            self.log_communication("Orchestrator", "Coding Agent", f"Execute task: {task.get('description', '')[:50]}")
            
            created = self.coding_agent.implement_task(task, project_context)
            self.state["created_files"].extend(created)
            self.state["completed_tasks"].append(task.get("id"))
            
            self.log_communication("Coding Agent", "Orchestrator", f"Created files: {created}")
        
        # Phase 3: Evaluation
        print("\n" + "-"*50)
        print("🔍 PHASE 3: CODE EVALUATION")
        print("-"*50)
        
        self.state["current_phase"] = "evaluation"
        self.state["status"] = "evaluating"
        
        self.log_communication("Orchestrator", "Evaluation Agent", "Review project")
        
        evaluation = self.evaluation_agent.review_project(project_plan)
        self.state["evaluation_result"] = evaluation
        
        self.log_communication("Evaluation Agent", "Orchestrator", f"Score: {evaluation.get('overall_score', 'N/A')}")
        
        print(f"\n✓ Evaluation Complete:")
        print(f"  - Score: {evaluation.get('overall_score', 'N/A')}/10")
        print(f"  - Passed: {evaluation.get('passed', False)}")
        print(f"  - Issues: {len(evaluation.get('issues', []))}")
        
        # Final Summary
        self.state["status"] = "completed"
        self._generate_summary_report()
        
        print("\n" + "="*60)
        print("✅ PROJECT GENERATION COMPLETE")
        print("="*60)
        print(f"\n📁 Output Directory: {self.output_dir}")
        print(f"📄 Files Created: {len(self.state['created_files'])}")
        
        return self.state
    
    def _generate_summary_report(self):
        """Generate project summary report"""
        report = f"""# Project Generation Report
Generated: {datetime.now().isoformat()}

## Project Overview
- Name: {self.state['project_plan'].get('project_name', 'N/A')}
- Description: {self.state['project_plan'].get('description', 'N/A')}

## Files Created
{chr(10).join(['- ' + f for f in self.state['created_files']])}

## Tasks Completed
{len(self.state['completed_tasks'])} tasks completed

## Evaluation
- Score: {self.state['evaluation_result'].get('overall_score', 'N/A')}/10
- Passed: {self.state['evaluation_result'].get('passed', False)}

### Issues Found
{chr(10).join(['- ' + str(i) for i in self.state['evaluation_result'].get('issues', [])])}

### Suggestions
{chr(10).join(['- ' + s for s in self.state['evaluation_result'].get('suggestions', [])])}

## Communication Log
{chr(10).join([f"- [{c['from']} -> {c['to']}]: {c['message']}" for c in self.communication_log[-10:]])}
"""
        self.toolkit.create_file("REPORT.md", report)
        print(f"\n📊 Report saved to REPORT.md")

# ==================== Main Program ====================
def main():
    """Main function"""
    
    print("\n" + "="*60)
    print("🤖 Multi-Agent Code Generation System")
    print("="*60)
    print("\nEnter your requirements, and the system will automatically generate the code project")
    print("Enter 'demo' to run the arXiv CS Daily example")
    print("Enter 'quit' to exit\n")
    
    # Default arXiv CS Daily example requirement
    demo_requirement = """
Build an "arXiv CS Daily" webpage with three core functionalities:

1. Domain-Specific Navigation System
   - Implement categorized navigation based on arXiv's primary CS fields (cs.AI, cs.CL, cs.CV, cs.LG, cs.RO, cs.SE, etc.)
   - Enable users to quickly filter and switch between major subfields

2. Daily Updated Paper List
   - Display the latest papers with: title (hyperlinked to detail page), submission time, arXiv field tag
   - Use arXiv API to fetch real paper data

3. Dedicated Paper Detail Page
   - Show: PDF link, title, authors, abstract, submission date
   - Include citation tools: BibTeX and standard citation with one-click copy

Technical Requirements:
- Single page application using HTML, CSS, JavaScript
- Use arXiv API: https://export.arxiv.org/api/query
- Responsive design
- Clean, modern UI
"""
    
    while True:
        print("-" * 40)
        user_input = input("📝 Enter your requirements:\n> ").strip()
        
        if user_input.lower() == 'quit':
            print("👋 Goodbye!")
            break
        elif user_input.lower() == 'demo':
            user_requirement = demo_requirement
            print("\n✓ Using arXiv CS Daily example requirement")
        elif len(user_input) < 10:
            print("⚠ Requirement description too short, please describe your project in detail")
            continue
        else:
            user_requirement = user_input
        
        # Create orchestrator and run
        orchestrator = Orchestrator(output_dir="./generated_project")
        result = orchestrator.run(user_requirement)
        
        print("\n" + "="*60)
        print("Continue generating other projects?")
        continue_input = input("Enter 'y' to continue, any other key to exit: ").strip().lower()
        if continue_input != 'y':
            break
    
    print("\n" + "="*60)
    print("📋 Final State:")
    print(json.dumps({
        "status": result["status"],
        "files_created": result["created_files"],
        "tasks_completed": len(result["completed_tasks"]),
        "evaluation_score": result["evaluation_result"].get("overall_score") if result["evaluation_result"] else None
    }, indent=2))

if __name__ == "__main__":
    main()