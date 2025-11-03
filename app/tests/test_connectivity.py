from app.config.model_loader import ModelLoader
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_deepseek import ChatDeepSeek
import logging

# Setup logging
LogUtil = logging.getLogger(__name__)

PROMPT = "Hello, are you online?"


def test_tongyi():
    loader = ModelLoader()
    llm = loader.load_model("tongyi")
    try:
        result = llm.invoke(PROMPT)
        LogUtil.info(f"Tongyi (Qwen) response: {result}")
    except Exception as e:
        LogUtil.error(f"Tongyi (Qwen) error: {e}", exc=e)


def test_deepseek():
    loader = ModelLoader()
    llm = loader.load_model("deepseek-chat")
    try:
        result = llm.invoke(PROMPT)
        LogUtil.info(f"Deepseek response: {result}")
    except Exception as e:
        LogUtil.error(f"Deepseek error: {e}", exc=e)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    LogUtil.info("Testing Tongyi (Qwen) connectivity...")
    test_tongyi()
    LogUtil.info("\nTesting Deepseek connectivity...")
    test_deepseek()
