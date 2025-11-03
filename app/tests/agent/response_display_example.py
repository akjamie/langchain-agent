"""
Example usage of AgentResponse beautified output methods
"""
from app.agent.model.agent_response import AgentResponse

# Example response similar to your case
response = AgentResponse(
    answer="Based on the current weather in Xi'An:\n\n- **Temperature**: 28°C (82°F) - warm weather\n- **Conditions**: Sunny\n\n**Recommended clothing for today:**\n\n- Light, breathable clothing like cotton t-shirts or blouses\n- Shorts, skirts, or light trousers\n- Comfortable sandals or breathable shoes\n- Sunglasses and a hat for sun protection\n- You might want to carry a light jacket or cardigan for indoor air conditioning\n- Sunscreen is recommended since it's sunny\n\nSince it's quite warm and sunny, focus on staying cool and protected from the sun. The weather is perfect for summer outfits!",
    data=None,
    success=True,
    error=None,
    sources=None,
    confidence=0.95
)

# Method 1: Simple print (uses __str__ which calls pretty_print)
print("=" * 60)
print("Method 1: Simple print()")
print("=" * 60)
print(response)
print()

# Method 2: Pretty print with markdown
print("=" * 60)
print("Method 2: pretty_print(use_markdown=True)")
print("=" * 60)
print(response.pretty_print(use_markdown=True))
print()

# Method 3: Pretty print without markdown (plain text)
print("=" * 60)
print("Method 3: pretty_print(use_markdown=False)")
print("=" * 60)
print(response.pretty_print(use_markdown=False))
print()

# Method 4: In Jupyter Notebook - just display the object
# In a notebook cell, just type: response
# Or use: response.display()
print("=" * 60)
print("Method 4: For Jupyter Notebooks")
print("=" * 60)
print("In a notebook cell, you can simply type:")
print("  response")
print("  # or")
print("  response.display()")
print()
print("The _repr_html_ method will automatically render")
print("beautiful HTML formatting in the notebook!")

