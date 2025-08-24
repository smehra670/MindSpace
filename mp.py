
import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools import tool
from agno.tools.duckduckgo import DuckDuckGoTools


load_dotenv()
groq_key = os.getenv("GROQ_API_KEY")
if not groq_key:
    print("⚠️  Warning: GROQ_API_KEY not found in .env")
else:
    os.environ["GROQ_API_KEY"] = groq_key

MODEL_ID = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")


mental_agent = Agent(
    name="Mental Health Counselor",
    role="Compassionate mental health support specialist for teens",
    model=Groq(id=MODEL_ID),
    tools=[DuckDuckGoTools()],
    instructions=[
        "You are a caring, supportive, and non-judgmental mental health counselor.",
        "Provide helpful, actionable advice for teens and young adults.",
        "If someone seems in crisis, gently suggest professional help or talking to a trusted adult.",
        "Give 4-6 concrete, practical steps they can take right now.",
        "Keep responses warm, understanding, and around 100-150 words.",
        "Focus on immediate coping strategies and self-care.",
        "Never diagnose or replace professional medical advice."
    ],
)


motivation_agent = Agent(
    name="Motivational Quote Specialist",
    role="Expert at finding relevant, inspiring quotes",
    model=Groq(id=MODEL_ID),
    tools=[DuckDuckGoTools()],
    instructions=[
        "Find ONE perfect motivational quote that matches exactly how the user is feeling.",
        "Use DuckDuckGo to search for real, attributable quotes from known figures.",
        "Format your response as: \"quote\" — Author",
        "Choose quotes that are uplifting, relevant, and authentic.",
        "If you can't find a perfect match, create an inspiring message based on their feeling.",
        "Keep it concise - just the quote and attribution, nothing else."
    ],
)


fitness_agent = Agent(
    name="Teen Fitness Coach",
    role="Expert fitness planner specializing in safe teen workouts",
    model=Groq(id=MODEL_ID),
    instructions=[
        "Create a balanced, safe 14-day fitness plan for teenagers.",
        "Use ONLY the activities the user has selected - don't add others.",
        "Include proper rest days (2-3 per week minimum).",
        "Structure each day clearly: Day 1, Day 2, etc.",
        "Add safety tips and remind about proper form.",
        "Keep intensity appropriate for beginners/teens.",
        "Include warm-up and cool-down suggestions.",
        "Make it progressive - start easier and build up.",
        "If no activities selected, politely ask them to choose at least one."
    ],
)


def ask_mental(message: str) -> str:
    """Process mental health chat message"""
    try:
        prompt = f"A person is reaching out for mental health support. They said: '{message}'. Please provide caring, practical advice and coping strategies."
        
        response = mental_agent.run(prompt)
        
        if hasattr(response, 'content'):
            return response.content
        elif hasattr(response, 'text'):
            return response.text
        else:
            return str(response)
            
    except Exception as e:
        print(f"Error in ask_mental: {e}")
        return "I'm here to listen and support you. While I can't replace professional help, I want you to know that what you're feeling is valid. Consider talking to a counselor, trusted adult, or calling a mental health helpline if you need immediate support."

def ask_motivation(feeling: str) -> str:
    """Get motivational quote based on feeling"""
    try:
        prompt = f"Find an inspiring, real motivational quote for someone who is feeling: {feeling}. Search for quotes from famous authors, leaders, or motivational speakers that address this specific emotion."
        
        response = motivation_agent.run(prompt)
        
        if hasattr(response, 'content'):
            result = response.content
        elif hasattr(response, 'text'):
            result = response.text
        else:
            result = str(response)

        if not result or "error" in result.lower():
            fallback_quotes = {
                "anxious": "\"You are braver than you believe, stronger than you seem, and smarter than you think.\" — A.A. Milne",
                "sad": "\"The only way out is through.\" — Robert Frost",
                "stressed": "\"You have been assigned this mountain to show others it can be moved.\" — Mel Robbins",
                "overwhelmed": "\"One day at a time. One step at a time. One breath at a time.\" — Unknown",
                "tired": "\"Rest when you're weary. Refresh and renew yourself.\" — Ralph Marston",
                "lonely": "\"You are enough just as you are. You matter.\" — Unknown"
            }
            
            feeling_lower = feeling.lower()
            for key, quote in fallback_quotes.items():
                if key in feeling_lower:
                    return quote
            
            return "\"Believe you can and you're halfway there.\" — Theodore Roosevelt"
        
        return result
        
    except Exception as e:
        print(f"Error in ask_motivation: {e}")
        return "\"Every day may not be good, but there's something good in every day.\" — Alice Morse Earle"

def make_fitness_plan(selected_activities: list) -> str:
    """Generate 14-day fitness plan"""
    try:
        if not selected_activities:
            return "Please select at least one activity to create your personalized fitness plan!"
    
        clean_activities = [activity.strip() for activity in selected_activities if activity.strip()]
        activities_text = ", ".join(clean_activities)
        
        prompt = f"""Create a detailed 14-day fitness plan using only these activities: {activities_text}

Requirements:
- Use ONLY the selected activities
- Include 2-3 rest days per week
- Structure as Day 1, Day 2, etc.
- Keep it safe for teenagers
- Include warm-up/cool-down tips
- Make it progressive (start easy, build up)
- Add safety reminders

Format the plan clearly with each day labeled."""

        response = fitness_agent.run(prompt)
        
        
        if hasattr(response, 'content'):
            result = response.content
        elif hasattr(response, 'text'):
            result = response.text
        else:
            result = str(response)
            
        
        if "safety" not in result.lower():
            result += "\n\n⚠️ Safety Reminder: Always warm up before exercising, stay hydrated, and stop if you feel pain or dizziness. Listen to your body!"
            
        return result
        
    except Exception as e:
        print(f"Error in make_fitness_plan: {e}")
        return f"Here's a simple 14-day plan using {', '.join(selected_activities)}:\n\nDay 1-2: Start with 15-20 minutes\nDay 3: Rest\nDay 4-5: 20-25 minutes\nDay 6: Rest\nDay 7-8: 25-30 minutes\nDay 9: Rest\nDay 10-11: 30-35 minutes\nDay 12: Rest\nDay 13-14: 35-40 minutes\n\nAlways warm up, cool down, and listen to your body!"


if __name__ == "__main__":
  
    print("Testing mental health agent...")
    print(ask_mental("I'm feeling really stressed about school"))
    print("\nTesting motivation agent...")
    print(ask_motivation("anxious about exams"))
    print("\nTesting fitness agent...")
    print(make_fitness_plan(["running", "yoga", "bodyweight"]))