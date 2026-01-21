"""Knowledge base initialization for RAG system.

Populates the vector store with nutrition and recipe knowledge.
"""

from typing import List
from agent.rag.vector_store import VectorStore


# Nutrition and meal planning knowledge base
NUTRITION_KNOWLEDGE = [
    # Weight Loss Knowledge
    "For weight loss, maintain a calorie deficit of 300-500 calories below your Total Daily Energy Expenditure (TDEE). Focus on high-protein foods (25-30% of calories) to preserve muscle mass and increase satiety.",
    
    "High-fiber foods like vegetables, fruits, legumes, and whole grains promote weight loss by increasing fullness and reducing overall calorie intake. Aim for 25-35g of fiber daily.",
    
    "Lean proteins such as chicken breast, fish, tofu, Greek yogurt, and egg whites are essential for weight loss. They have high thermic effect and help maintain metabolism during calorie restriction.",
    
    "Avoid liquid calories from sugary drinks, alcohol, and excessive fruit juices during weight loss. These provide calories without satiety signals.",
    
    # Muscle Gain Knowledge
    "For muscle gain, consume 1.6-2.2g of protein per kg of body weight daily. Distribute protein intake across 3-6 meals for optimal muscle protein synthesis.",
    
    "Muscle building requires a calorie surplus of 200-400 calories above TDEE. Focus on nutrient-dense foods rather than empty calories.",
    
    "Post-workout nutrition is crucial for muscle recovery. Consume 20-40g of protein within 2 hours after training, combined with carbohydrates to replenish glycogen.",
    
    "Complete protein sources include eggs, chicken, beef, fish, dairy, quinoa, and soy. These contain all essential amino acids needed for muscle growth.",
    
    # General Health Knowledge
    "A balanced diet includes all macronutrients: 45-65% carbohydrates, 20-35% fats, and 10-35% protein. Prioritize whole, minimally processed foods.",
    
    "Essential micronutrients come from colorful vegetables and fruits. Aim for 5-9 servings daily, focusing on variety to ensure comprehensive vitamin and mineral intake.",
    
    "Healthy fats from avocados, nuts, seeds, olive oil, and fatty fish support hormone production, brain health, and nutrient absorption. Include them in moderation.",
    
    "Hydration is fundamental to health. Drink 8-10 glasses of water daily, more during exercise. Water supports digestion, nutrient transport, and temperature regulation.",
    
    # Sports Performance Knowledge
    "Athletes need 1.2-2.0g protein per kg body weight, depending on sport intensity. Endurance athletes need more carbohydrates (60-70% of calories).",
    
    "Pre-workout meals should be consumed 2-3 hours before exercise, focusing on easily digestible carbohydrates and moderate protein. Avoid high-fat and high-fiber foods.",
    
    "Carbohydrate loading before endurance events can increase glycogen stores by 20-40%. Consume 8-10g carbs per kg body weight 1-2 days before competition.",
    
    "Recovery nutrition should include a 3:1 or 4:1 ratio of carbohydrates to protein within 30 minutes post-exercise to optimize glycogen replenishment and muscle repair.",
    
    # Breakfast Recipes
    "Protein-rich breakfast: Greek yogurt parfait with berries, granola, and honey. Provides 20-25g protein, antioxidants, and sustained energy. Ideal for muscle maintenance and morning satiety.",
    
    "Energy-boosting breakfast: Oatmeal with banana, almond butter, and chia seeds. High in fiber, slow-release carbs, and healthy fats. Perfect for sustained morning energy.",
    
    "Low-calorie breakfast for weight loss: Egg white omelet with spinach, tomatoes, and mushrooms. Only 150-200 calories but high in protein and nutrients.",
    
    "Athletic performance breakfast: Whole grain toast with avocado and poached eggs. Provides quality carbs, healthy fats, and protein for pre-workout fuel.",
    
    # Lunch Recipes
    "Balanced lunch: Grilled chicken breast with quinoa and roasted vegetables. Complete protein, complex carbs, and fiber-rich vegetables support any fitness goal.",
    
    "Vegetarian protein lunch: Lentil and chickpea salad with tahini dressing. Provides plant-based protein, fiber, and essential nutrients without meat.",
    
    "Low-carb lunch for weight loss: Large mixed green salad with grilled salmon, olive oil, and lemon. High protein, omega-3s, minimal calories.",
    
    "High-calorie lunch for muscle gain: Brown rice bowl with ground turkey, black beans, cheese, and guacamole. Calorie-dense with 600-800 calories and 40g+ protein.",
    
    # Dinner Recipes
    "Lean dinner option: Baked cod with steamed broccoli and sweet potato. Low in calories, high in protein and micronutrients. Great for weight management.",
    
    "Muscle-building dinner: Grass-fed steak with mashed potatoes and asparagus. High-quality protein, iron, and B vitamins support muscle growth and recovery.",
    
    "Plant-based dinner: Tofu stir-fry with mixed vegetables and brown rice. Complete protein from tofu, fiber from vegetables, complex carbs from rice.",
    
    "Mediterranean dinner: Grilled chicken with Greek salad and whole wheat pita. Healthy fats from olive oil, lean protein, and whole grains.",
    
    # Dietary Restrictions
    "Gluten-free alternatives: Replace wheat products with quinoa, rice, corn, buckwheat, or gluten-free oats. Always check labels for hidden gluten in sauces and seasonings.",
    
    "Vegan protein sources: Combine legumes with grains for complete proteins. Examples: beans with rice, hummus with pita, tofu with quinoa, lentils with barley.",
    
    "Dairy-free calcium sources: Fortified plant milks, leafy greens (kale, collards), almonds, tahini, and fortified orange juice provide adequate calcium.",
    
    "Keto-friendly meals: Focus on high-fat, moderate-protein, very low-carb foods. Include avocados, coconut oil, nuts, fatty fish, eggs, and non-starchy vegetables.",
    
    # Snack Ideas
    "Protein-rich snacks: Hard-boiled eggs, Greek yogurt, cottage cheese, protein shakes, or beef jerky. Ideal between meals to maintain muscle mass.",
    
    "Energy-boosting snacks: Mixed nuts and dried fruit, apple with almond butter, or whole grain crackers with hummus. Provide sustained energy.",
    
    "Low-calorie snacks for weight loss: Cucumber slices, cherry tomatoes, sugar-free gelatin, or air-popped popcorn. High volume, low calories.",
    
    # Meal Timing
    "Intermittent fasting can support weight loss by creating a calorie deficit. Common patterns include 16:8 (16 hours fasting, 8 hours eating) or 5:2 (normal eating 5 days, restricted calories 2 days).",
    
    "Meal frequency: 3-6 meals per day work equally well if total daily calories and macros are matched. Choose what fits your lifestyle and hunger patterns.",
    
    "Pre-sleep nutrition: Slow-digesting protein like casein (cottage cheese) before bed can support overnight muscle recovery without disrupting sleep.",
]


def initialize_knowledge_base(vector_store: VectorStore) -> int:
    """Initialize the vector store with nutrition knowledge.
    
    Args:
        vector_store: VectorStore instance to populate
        
    Returns:
        Number of documents added
    """
    # Check if already populated
    if vector_store.count_documents() > 0:
        print(f"Knowledge base already contains {vector_store.count_documents()} documents.")
        return vector_store.count_documents()
    
    # Add documents
    metadatas = [{"source": "nutrition_knowledge", "index": i} 
                 for i in range(len(NUTRITION_KNOWLEDGE))]
    
    vector_store.add_documents(
        documents=NUTRITION_KNOWLEDGE,
        metadatas=metadatas
    )
    
    count = vector_store.count_documents()
    print(f"Initialized knowledge base with {count} documents.")
    
    return count


def add_custom_knowledge(vector_store: VectorStore, documents: List[str]) -> int:
    """Add custom knowledge documents to the vector store.
    
    Args:
        vector_store: VectorStore instance
        documents: List of document strings to add
        
    Returns:
        Number of documents added
    """
    metadatas = [{"source": "custom", "index": i} 
                 for i in range(len(documents))]
    
    vector_store.add_documents(
        documents=documents,
        metadatas=metadatas
    )
    
    return len(documents)
