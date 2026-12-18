import ast
import operator
import os
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv
from langchain_tavily import TavilySearch
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_community.tools import WikipediaQueryRun

load_dotenv()


# ==========================================
# 1. TAVILY SEARCH TOOL
# ==========================================

def tavily_search(query: str):
    """
    Search the internet for recent information
    using Tavily.
    """

    try:
        api_key = os.getenv("TAVILY_API_KEY")

        if not api_key:
            raise ValueError("Tavily API key is missing.")

        search_tool = TavilySearch(
            max_results=5,
            topic="general",
            tavily_api_key=api_key
        )

        results = search_tool.invoke(query)

        return {
            "success": True,
            "tool": "Tavily Search",
            "data": results
        }

    except Exception as e:
        return {
            "success": False,
            "tool": "Tavily Search",
            "error": str(e)
        }

search_tool = TavilySearch(
    max_results=5,
    topic="general"
)

# ==========================================
# 2. WIKIPEDIA TOOL
# ==========================================

def wikipedia_search(query: str):
    """
    Retrieve background knowledge from Wikipedia.
    """

    try:
        wrapper = WikipediaAPIWrapper(
            top_k_results=2,
            doc_content_chars_max=4000
        )

        wiki_tool = WikipediaQueryRun(
            api_wrapper=wrapper
        )

        result = wiki_tool.run(query)

        return {
            "success": True,
            "tool": "Wikipedia",
            "data": result
        }

    except Exception as e:
        return {
            "success": False,
            "tool": "Wikipedia",
            "error": str(e)
        }


# ==========================================
# 3. SAFE CALCULATOR TOOL
# ==========================================

ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg
}


def safe_calculate(expression: str):
    """
    Safely evaluate mathematical expressions
    without using unrestricted eval().
    """

    try:

        if len(expression) > 200:
            raise ValueError("Expression is too long.")

        tree = ast.parse(expression, mode="eval")

        def calculate(node):

            if isinstance(node, ast.Expression):
                return calculate(node.body)

            if isinstance(node, ast.Constant):
                if type(node.value) not in (int, float):
                    raise ValueError("Only numbers are allowed.")

                return node.value

            if isinstance(node, ast.BinOp):

                op_type = type(node.op)

                if op_type not in ALLOWED_OPERATORS:
                    raise ValueError("Operator not allowed.")

                left = calculate(node.left)
                right = calculate(node.right)

                # Prevent excessive calculations
                if op_type is ast.Pow and abs(right) > 10:
                    raise ValueError("Exponent is too large.")

                result = ALLOWED_OPERATORS[op_type](left, right)

                if isinstance(result, (int, float)):
                    if abs(result) > 1e100:
                        raise ValueError("Result is too large.")

                return result

            if isinstance(node, ast.UnaryOp):

                op_type = type(node.op)

                if op_type not in ALLOWED_OPERATORS:
                    raise ValueError("Unary operator not allowed.")

                return ALLOWED_OPERATORS[op_type](
                    calculate(node.operand)
                )

            raise ValueError("Invalid mathematical expression.")

        result = calculate(tree)

        return {
            "success": True,
            "tool": "Calculator",
            "expression": expression,
            "result": result
        }

    except Exception as e:
        return {
            "success": False,
            "tool": "Calculator",
            "error": str(e)
        }


# ==========================================
# 4. DATE AND TIME TOOL
# ==========================================

def get_datetime(timezone: str = "Asia/Karachi"):
    """
    Get current date, time and weekday
    for a requested timezone.
    """

    try:

        current_time = datetime.now(ZoneInfo(timezone))

        return {
            "success": True,
            "tool": "Date and Time",
            "timezone": timezone,
            "date": current_time.strftime("%Y-%m-%d"),
            "time": current_time.strftime("%H:%M:%S"),
            "day": current_time.strftime("%A"),
            "formatted": current_time.strftime(
                "%A, %d %B %Y at %I:%M %p"
            )
        }

    except ZoneInfoNotFoundError:
        return {
            "success": False,
            "tool": "Date and Time",
            "error": f"Unknown timezone: {timezone}"
        }

    except Exception as e:
        return {
            "success": False,
            "tool": "Date and Time",
            "error": str(e)
        }


# ==========================================
# 5. CUSTOM CAREER ANALYSIS TOOL
# ==========================================

CAREER_SKILLS = {

    "unity": [
        "C# Programming",
        "Unity Engine",
        "Game Physics",
        "Animation",
        "Game Optimization",
        "Firebase",
        "Game Analytics"
    ],

    "flutter": [
        "Dart Programming",
        "Flutter",
        "REST APIs",
        "Firebase",
        "State Management",
        "Clean Architecture"
    ],

    "artificial intelligence": [
        "Python",
        "Machine Learning",
        "LangChain",
        "LangGraph",
        "RAG",
        "LLM Integration"
    ],

    "python": [
        "Python Programming",
        "Data Structures",
        "APIs",
        "Automation",
        "Backend Development"
    ],

    "software engineering": [
        "Programming",
        "Data Structures",
        "Algorithms",
        "Git",
        "Software Architecture",
        "Testing"
    ]
}


def career_skill_analyzer(domain: str):
    """
    Custom tool that recommends important
    skills for a software career domain.
    """

    try:

        normalized_domain = domain.lower().strip()

        skills = CAREER_SKILLS.get(normalized_domain)

        if not skills:
            return {
                "success": False,
                "tool": "Career Skill Analyzer",
                "error": (
                    "Domain not found. Available domains: "
                    + ", ".join(CAREER_SKILLS.keys())
                )
            }

        return {
            "success": True,
            "tool": "Career Skill Analyzer",
            "domain": domain,
            "recommended_skills": skills,
            "total_skills": len(skills)
        }

    except Exception as e:
        return {
            "success": False,
            "tool": "Career Skill Analyzer",
            "error": str(e)
        }


if __name__ == "__main__":

    print("\n--- CALCULATOR TEST ---")
    print(safe_calculate("(50000 + 10000) * 2"))

    print("\n--- DATE TIME TEST ---")
    print(get_datetime("Asia/Karachi"))

    print("\n--- CAREER TOOL TEST ---")
    print(career_skill_analyzer("unity"))

    print("\n--- WIKIPEDIA TEST ---")
    print(wikipedia_search("Artificial Intelligence"))

    print("\n--- TAVILY TEST ---")
    print(tavily_search("Latest artificial intelligence news"))
