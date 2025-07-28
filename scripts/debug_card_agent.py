# scripts/debug_card_agent.py

import os
import sys
import json
from dotenv import load_dotenv

# -- Path Setup --
# Add the project root to the Python path to allow absolute imports from `src`
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.agents.card_agent import CardAgent

def main():
    """
    A standalone script to quickly debug the CardAgent.
    Modify the input variables below to test different scenarios.
    """
    print("--- [Debug Script] Loading environment variables... ---")
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("CRITICAL ERROR: GOOGLE_API_KEY is not set in the environment.")
        return

    print("--- [Debug Script] Initializing CardAgent... ---")
    # The CardAgent's core function doesn't require tools, so we pass an empty list.
    card_agent = CardAgent(tools=[], debug_mode=True)
    
    # --- !!! MODIFY YOUR INPUTS FOR DEBUGGING HERE !!! ---
    world_bible_content = """
    - World: Aethel, a realm of eternal twilight.
    - Factions: 
        - Starlight Sentinels: Warriors who draw power from constellations.
        - Shadow Weavers: Mages who manipulate darkness and illusions.
    - Key Conflict: The struggle to control the Orrery of Night, an artifact that can usher in either endless day or eternal night.
    """
    
    generation_blueprint_json = json.dumps({
        "chapter_name": "The Celestial Standoff",
        "total_cards": 10,
        "type_distribution": {"Character Card": 5, "Spell Card": 5}
    }, indent=2)

    specific_instruction = "Please generate 3 'Character Card' cards for the 'Starlight Sentinels' faction."
    # --- End of Inputs ---

    print("--- [Debug Script] Invoking agent with the following inputs: ---")
    print(f"[World Bible]:\n{world_bible_content}")
    print(f"[Generation Blueprint]:\n{generation_blueprint_json}")
    print(f"[Specific Instruction]: {specific_instruction}")
    print("----------------------------------------------------------------")

    # Get the executor and invoke it
    executor = card_agent.as_executor()
    result = executor.invoke({
        "world_bible_content": world_bible_content,
        "generation_blueprint_json": generation_blueprint_json,
        "specific_instruction": specific_instruction
    })

    # Process and print the output
    output_text = result.get("output")
    if not output_text:
        print("\n--- [Debug Script] Agent returned no output. ---")
        return

    print("\n--- [Debug Script] Agent Raw Output: ---")
    print(output_text)

    try:
        # Clean up potential markdown fences for reliable parsing
        cleaned_json_str = output_text.strip().replace("```json", "").replace("```", "").strip()
        card_list = json.loads(cleaned_json_str)
        
        print("\n--- [Debug Script] Parsed JSON Output: ---")
        print(json.dumps(card_list, indent=2, ensure_ascii=False))
        print(f"\nSuccessfully parsed {len(card_list)} cards.")

    except (json.JSONDecodeError, TypeError) as e:
        print(f"\n--- [Debug Script] ERROR: Failed to parse output as JSON. ---")
        print(f"Error details: {e}")

if __name__ == "__main__":
    main()
