import os
from dotenv import load_dotenv
import streamlit as st
from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.duckduckgo import DuckDuckGoTools


load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("❌ Google API Key not found! Please set it in a .env file.")

os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY



# Dietary planner agent
dietary_plan = Agent(
    model=Gemini(id="gemini-1.5-flash"),
    description="Creates personalized dietary plans based on user input",
    instructions=[
        "Generate a personalized diet plan based on the user's preferences, dietary restrictions, and health goals.",
        "Consider dietary preferences like keto, vegetarian, or low carb.",
        "Ensure proper hydration and electrolyte balance.",
        "Provide a balanced intake of macronutrients (carbohydrates, proteins, and fats) and micronutrients.",
        "Suggest meal prep tips for easy implementation.",
        "If necessary, search the web using DuckDuckGo to find recipes or dietary information.",
    ],
    tools=[DuckDuckGoTools()],
    show_tool_calls=True,
    markdown=True,
)

# Fitness trainer agent
fitness_trainer = Agent(
    model=Gemini(id="gemini-1.5-flash"),
    description="Provides personalized fitness training plans based on user input",
    instructions=[
        "Generate a personalized fitness training plan based on the user's preferences, fitness level, and goals.",
        "Consider the user's current fitness level, available equipment, and preferred workout types.",
        "Ensure a balanced approach to strength training, cardio, and flexibility.",
        "Suggest warm-up and cool-down routines.",
        "Provide safety tips and injury prevention advice.",
        "If necessary, search the web using DuckDuckGo to find exercises or fitness tips.",
    ],
    tools=[DuckDuckGoTools()],
    show_tool_calls=True,
    markdown=True,
)

# Team leader agent (
team_lead = Agent(
    model=Gemini(id="gemini-1.5-flash"),
    description="Combines dietary and fitness plans into a comprehensive health plan",
    instructions=[
        "Merge the dietary plan and fitness training plan into a comprehensive health plan.",
        "Ensure the health plan is balanced and considers the user's dietary preferences, fitness level, and goals.",
        "Provide a clear structure for the health plan, including sections for diet, exercise, and hydration.",
        "Suggest meal prep tips and workout schedules.",
        "Provide guidance on tracking progress and making adjustments.",
    ],
    markdown=True,
)



def get_dietary_plan(age, weight, height, activity_level, dietary_preferences, fitness_goals):
    prompt = (
        f"Create a personalized dietary plan for a {age}-year-old individual weighing {weight} kg, "
        f"with a height of {height} cm, with an activity level of '{activity_level}', "
        f"following a '{dietary_preferences}' diet, aiming for '{fitness_goals}'. "
        f"Include meal suggestions, hydration tips, and macronutrient breakdown."
    )
    return dietary_plan.run(prompt)

def get_fitness_plan(age, weight, height, activity_level, fitness_goals):
    prompt = (
        f"Generate a personalized fitness training plan for a {age}-year-old individual weighing {weight} kg, "
        f"with a height of {height} cm, with an activity level of '{activity_level}', aiming for '{fitness_goals}'. "
        f"Include warm-ups, exercises, and cool-downs, and provide safety tips."
    )
    return fitness_trainer.run(prompt)

def get_full_health_plan(age, weight, height, activity_level, dietary_preferences, fitness_goals):
    dietary_plan_text = get_dietary_plan(age, weight, height, activity_level, dietary_preferences, fitness_goals)
    fitness_plan_text = get_fitness_plan(age, weight, height, activity_level, fitness_goals)

    prompt = (
        f"Combine the following dietary plan and fitness training plan into a comprehensive health plan:\n\n"
        f"Dietary Plan:\n{dietary_plan_text}\n\n"
        f"Fitness Training Plan:\n{fitness_plan_text}\n\n"
        "Provide a clear structure for the health plan, including sections for diet, exercise, and hydration."
    )
    return team_lead.run(prompt)

# Streamlit UI

st.set_page_config(page_title="Fitness Coach", page_icon="💪", layout="wide")

# Custom CSS
st.markdown(
    """
    <style>
    .title {
        text-align: center;
        font-size: 2.5em;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 20px;
    }
    .subtitle {
        text-align: center;
        font-size: 1.5em;
        color: #34495e;
        margin-bottom: 20px;
    }
    .sidebar {
        background-color: #f5f5f5;
        padding: 20px;
        border-radius: 10px;
    }
    .content {
        padding: 20px;
        background-color: #E0F7FA;
        border-radius: 10px;
        margin-top: 20px;
    }
    .goal-card {
        padding: 20px;
        background-color: #ffffff;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Title
st.markdown("<h1 class='title'>Fitness Coach</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Your Personal Fitness and Dietary Planner</p>", unsafe_allow_html=True)

# Sidebar inputs
st.sidebar.header("Health and Fitness Inputs")
st.sidebar.subheader("Personalize your fitness and dietary plan")

age = st.sidebar.number_input("Age (years)", min_value=1, max_value=100, value=30)
weight = st.sidebar.number_input("Weight (kg)", min_value=30, max_value=200, value=70)
height = st.sidebar.number_input("Height (cm)", min_value=100, max_value=250, value=170)
activity_level = st.sidebar.selectbox("Activity Level", ["Low", "Moderate", "High"])
dietary_preferences = st.sidebar.selectbox(
    "Dietary Preferences",
    ["None", "Vegetarian", "Keto", "Low Carb", "Balanced"]  # fixed duplicate "Vegetarian"
)
fitness_goals = st.sidebar.selectbox(
    "Fitness Goals",
    ["Weight Loss", "Muscle Gain", "Endurance", "Flexibility", "Overall Health"]
)

# Divider
st.markdown("---")

# Name input
name = st.text_input("Enter your name", placeholder="John Doe")

# Generate plan button
if st.sidebar.button("Generate Health Plan"):
    with st.spinner("Generating your personalized health plan..."):
        try:
            health_plan = get_full_health_plan(age, weight, height, activity_level, dietary_preferences, fitness_goals)
            st.markdown(health_plan.content)
            
            st.info("✅ This is your customized health and fitness plan. Stay hydrated and consult a healthcare professional if needed.")
            
            # Motivational card
            st.markdown(
                """
                <div class="goal-card">
                    <h2>Keep Pushing Forward! 💪</h2>
                    <p>Every step towards your goal is a step towards a healthier you. Stay consistent and motivated!</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        except Exception as e:
            st.error(f"⚠️ Error generating health plan: {e}")
