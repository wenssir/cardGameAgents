# tests/test_card_agent.py

import unittest
import os
import json
from dotenv import load_dotenv

# Since we are running this from the root directory with `python -m unittest ...`, 
# we can use absolute imports from the `src` directory.
from src.agents.card_agent import CardAgent

class TestCardAgent(unittest.TestCase):
    """
    A test suite for the CardAgent.
    This test focuses on the agent's core capability: generating structured JSON 
    output based on a detailed prompt. It calls a real LLM, so an API key is required.
    """

    def setUp(self):
        """
        Set up the test environment before each test.
        """
        print("\n--- Setting up for a new test ---")
        load_dotenv()
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key or self.api_key == "YOUR_API_KEY_HERE":
            self.fail("CRITICAL ERROR: GOOGLE_API_KEY is not set in the environment.")
        
        # The CardAgent no longer needs tools for its core generation task.
        self.agent = CardAgent(tools=[], debug_mode=True)

    def test_card_generation_from_blueprint(self):
        """
        Tests if the CardAgent can correctly generate a JSON array of cards
        based on a world bible, a generation blueprint, and a specific instruction.
        """
        print("--- Running test: test_card_generation_from_blueprint ---")

        # 1. Define mock inputs that match the agent's prompt template
        world_bible_content = """
        - World: Aethel
        - Factions: Solari Empire (sun-worshippers), Lunari Cult (moon-followers)
        - Key Conflict: The eternal war between sun and moon.
        """
        
        generation_blueprint_json = json.dumps({
            "chapter_name": "The Eclipse War",
            "total_cards": 5,
            "type_distribution": {"Action Card": 2, "Character Card": 3}
        }, indent=2)

        specific_instruction = "Please generate 2 'Action Card' cards for the 'Solari Empire' faction."

        # 2. Get the executor and invoke it with the correct input structure
        executor = self.agent.as_executor()
        result = executor.invoke({
            "world_bible_content": world_bible_content,
            "generation_blueprint_json": generation_blueprint_json,
            "specific_instruction": specific_instruction
        })

        # 3. Validate the output
        output_text = result.get("output")
        print(f"Agent Raw Output:\n{output_text}")
        self.assertIsNotNone(output_text, "Agent should return an output string.")

        try:
            # Clean up potential markdown fences
            cleaned_json_str = output_text.strip().replace("```json", "").replace("```", "").strip()
            card_list = json.loads(cleaned_json_str)
            
            self.assertIsInstance(card_list, list, "The output should be a JSON list.")
            self.assertGreater(len(card_list), 0, "The generated card list should not be empty.")
            
            # Check the structure of the first card
            first_card = card_list[0]
            self.assertIn("card_name", first_card)
            self.assertIn("faction", first_card)
            self.assertIn("card_type", first_card)
            self.assertIn("rarity", first_card)
            self.assertIn("effect_text", first_card)
            self.assertIn("flavor_text", first_card)
            
            print(f"Successfully parsed {len(card_list)} cards.")
            print("Test Passed.")

        except (json.JSONDecodeError, TypeError) as e:
            self.fail(f"The agent's output is not valid JSON. Error: {e}\nOutput was: {output_text}")

if __name__ == '__main__':
    unittest.main()