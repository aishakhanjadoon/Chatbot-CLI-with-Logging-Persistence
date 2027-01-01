import logging
from typing import  Dict, List
from datetime import datetime
import json
from openai import OpenAI
import uuid
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

def logger_setup():
    logger = logging.getLogger("chatbot")
    logger.setLevel(logging.DEBUG)
    
    if not logger.handlers:
        
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)  
        file_handler = logging.FileHandler('chatbot.log')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def initialize_client(is_ollama:bool = True):
    if is_ollama:
        client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")
    else:
        client = OpenAI()
    return client

class Chatbot:
    def __init__(self, is_ollama:bool = True):
        self.logger = logger_setup()
        self.client = initialize_client(is_ollama)
        self.model = "phi4-mini:latest" if is_ollama else "gpt-4o"
        self.session_id = str(uuid.uuid4())
        self.messages: List[Dict[str, str]] = self.initialize_chat()

    def initialize_chat(self)-> List[Dict[str, str]]:
        self.messages = [
            {"role": "system", "content": "You are a helpful assistant."}
        ]
        return self.messages

    def chat(self, user_input: str) -> str:
        self.messages.append({"role": "user", "content": user_input})
        log = {
            
            "timestamp": datetime.now().isoformat(),
            "level": "INFO",
            "role": "user",
            "user_input": user_input,
            "metadata": {
                "session_id": self.session_id,
                "model": self.model
            }
        }
        self.logger.info(json.dumps(log))
        
        start_time = datetime.now()
        try:
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.messages  # type: ignore
            )
        except Exception as e:
            self.messages.pop()
            self.logger.error(
                json.dumps({
                "timestamp": datetime.now().isoformat(),
                "level": "ERROR",
                "type": "error",
                "error_message": str(e),
                "metadata": {
                    "session_id": self.session_id,
                    "model": self.model
                }
            }))
            raise RuntimeError (f"Error during chat completion: {e}") from e
            
        response_time = (datetime.now() - start_time).total_seconds()
        assistant_response = response.choices[0].message.content
        
        if assistant_response is None:
            self.logger.error(
                json.dumps({
                "timestamp": datetime.now().isoformat(),
                "level": "ERROR",
                "type": "error",
                "error_message": "Assistant returned no content",
                "metadata": {
                    "session_id": self.session_id,
                    "model": self.model
                }
            }))
            raise RuntimeError("Assistant returned no content") 
        
        usage = getattr(response, 'usage', None)
        tokens_used = getattr(usage, 'total_tokens', None) if usage else None

        self.logger.info(
            json.dumps({
                "timestamp": datetime.now().isoformat(),
                "level": "INFO",
                "role": "assistant",
                "assistant_response": assistant_response,
                "metadata": {
                    "session_id": self.session_id,
                    "model": self.model,
                    "response_time": response_time,
                    "tokens_used": tokens_used  
                }
            }))
        

        self.messages.append({"role": "assistant", "content": assistant_response})

        return assistant_response
    
    def save_conversation(self, filename: str = "conversation.json") -> None:
        with open(filename, 'w') as f:
            json.dump(self.messages, f, indent=4)
        self.logger.info(f"Conversation saved to {filename}")

    def load_conversation(self, filename: str = "conversation.json") -> None:
        with open(filename, 'r') as f:
            self.messages = json.load(f)
        self.logger.info(f"Conversation loaded from {filename}")

def main():
    is_ollama = True  # Set to False if you want to use OpenAI API
    save_path = Path("conversation.json")

    bot = Chatbot(is_ollama)
    if save_path.exists():
        bot.load_conversation(str(save_path))

    print("Welcome to the chatbot! Type 'exit' to quit.")

    try:
        while True:
            user_input = input("You: ")
            if user_input.lower() == "exit":
                break
            try:
                response = bot.chat(user_input)
                print(f"Bot: {response}")
            except Exception as e:
                print(f"An error occurred: {e}")
    finally:
        bot.save_conversation(str(save_path))   
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting the chatbot. Goodbye!")
