"""
Router Module
Routes prompts to appropriate agents based on extracted context
"""

import json
from typing import Dict, Any


class PromptRouter:
    """Intelligent routing system for prompt distribution"""
    
    def __init__(self, rules_path: str = "rules.json"):
        """
        Initialize router with routing rules
        
        Args:
            rules_path: Path to JSON file containing routing rules
        """
        self.rules_path = rules_path
        self.rules = self._load_rules()
        self.routing_history = []
    
    def _load_rules(self) -> Dict[str, Any]:
        """Load routing rules from JSON file"""
        try:
            with open(self.rules_path, 'r') as f:
                rules = json.load(f)
                print(f"✅ Loaded routing rules from {self.rules_path}")
                return rules
        except FileNotFoundError:
            print(f"⚠️ Warning: {self.rules_path} not found. Using default rules.")
            return self._get_default_rules()
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing {self.rules_path}: {e}")
            return self._get_default_rules()
    
    def _get_default_rules(self) -> Dict[str, Any]:
        """Return default routing rules if file not found"""
        return {
            "agents": {
                "coding_agent": {
                    "domains": ["coding", "programming", "development"],
                    "intents": ["technical_assistance", "debugging"],
                    "keywords": ["code", "function", "debug", "programming", "algorithm"],
                    "priority": 1
                },
                "marketing_agent": {
                    "domains": ["marketing", "advertising", "branding"],
                    "intents": ["business_strategy", "campaign_planning"],
                    "keywords": ["campaign", "marketing", "brand", "seo", "social media"],
                    "priority": 2
                },
                "recipe_agent": {
                    "domains": ["recipe", "cooking", "food"],
                    "intents": ["instructional", "cooking_guidance"],
                    "keywords": ["recipe", "cook", "bake", "ingredient", "meal"],
                    "priority": 1
                },
                "rnd_agent": {
                    "domains": ["rnd", "research", "innovation"],
                    "intents": ["research_development", "innovation"],
                    "keywords": ["research", "experiment", "hypothesis", "innovation"],
                    "priority": 2
                },
                "ux_agent": {
                    "domains": ["ux", "design", "interface"],
                    "intents": ["design_assistance", "ui_design"],
                    "keywords": ["design", "ux", "ui", "wireframe", "interface"],
                    "priority": 1
                },
                "data_science_agent": {
                    "domains": ["data_science", "analytics", "ml"],
                    "intents": ["data_analysis", "machine_learning"],
                    "keywords": ["data", "analysis", "ml", "statistics", "dataset"],
                    "priority": 1
                },
                "support_agent": {
                    "domains": ["support", "help", "assistance"],
                    "intents": ["customer_support", "troubleshooting"],
                    "keywords": ["help", "issue", "problem", "support", "error"],
                    "priority": 3
                },
                "qa_agent": {
                    "domains": ["qa", "testing", "quality"],
                    "intents": ["quality_assurance", "testing"],
                    "keywords": ["test", "qa", "quality", "bug", "validation"],
                    "priority": 1
                },
                "devops_agent": {
                    "domains": ["devops", "deployment", "infrastructure"],
                    "intents": ["deployment_operations", "infrastructure_management"],
                    "keywords": ["deploy", "devops", "ci/cd", "docker", "kubernetes"],
                    "priority": 1
                },
                "pm_agent": {
                    "domains": ["pm", "project_management", "planning"],
                    "intents": ["project_management", "planning"],
                    "keywords": ["project", "manage", "sprint", "agile", "timeline"],
                    "priority": 2
                }
            },
            "default_agent": "support_agent",
            "confidence_threshold": 0.6
        }
    
    def route(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route prompt to appropriate agent based on context
        
        Args:
            context: Extracted context from prompt
            
        Returns:
            Routing decision with agent selection and confidence
        """
        print("🔍 Analyzing context for routing...")
        print(f"📊 Intent: {context.get('intent', 'unknown')}")
        print(f"📊 Domain: {context.get('domain', 'unknown')}")
        print(f"📊 Keywords: {context.get('keywords', [])}")
        print()
        
        # Calculate scores for each agent
        agent_scores = {}
        
        for agent_name, agent_rules in self.rules["agents"].items():
            score = self._calculate_agent_score(context, agent_rules)
            agent_scores[agent_name] = score
        
        # Select agent with highest score
        if not agent_scores:
            selected_agent = self.rules["default_agent"]
            confidence = 0.5
            print(f"⚠️ No matching agents found. Using default: {selected_agent}")
        else:
            selected_agent = max(agent_scores, key=agent_scores.get)
            confidence = agent_scores[selected_agent]
            
            # Use default if confidence too low
            if confidence < self.rules.get("confidence_threshold", 0.6):
                print(f"⚠️ Low confidence ({confidence:.2f}). Using default agent.")
                selected_agent = self.rules["default_agent"]
                confidence = 0.5
        
        # Prepare routing decision
        routing_decision = {
            "agent": selected_agent,
            "confidence": round(confidence, 3),
            "all_scores": {k: round(v, 3) for k, v in agent_scores.items()},
            "reasoning": self._generate_reasoning(context, selected_agent, confidence),
            "timestamp": "simulated"
        }
        
        # Log routing decision
        self.routing_history.append(routing_decision)
        
        # Display routing decision
        print(f"✅ ROUTING DECISION:")
        print(f"   Selected Agent: {selected_agent}")
        print(f"   Confidence: {confidence:.1%}")
        print(f"   Reasoning: {routing_decision['reasoning']}")
        print()
        
        # Show top 3 candidate agents
        sorted_scores = sorted(agent_scores.items(), key=lambda x: x[1], reverse=True)[:3]
        if len(sorted_scores) > 1:
            print("📋 Top Candidate Agents:")
            for i, (agent, score) in enumerate(sorted_scores, 1):
                print(f"   {i}. {agent}: {score:.1%}")
            print()
        
        return routing_decision
    
    def _calculate_agent_score(self, context: Dict[str, Any], agent_rules: Dict[str, Any]) -> float:
        """
        Calculate matching score for an agent
        
        Args:
            context: Extracted context
            agent_rules: Rules for specific agent
            
        Returns:
            Score between 0 and 1
        """
        score = 0.0
        weights = {
            "domain": 0.4,
            "intent": 0.3,
            "keywords": 0.2,
            "complexity": 0.1
        }
        
        # Domain matching
        if context.get("domain") in agent_rules.get("domains", []):
            score += weights["domain"]
        
        # Intent matching
        if context.get("intent") in agent_rules.get("intents", []):
            score += weights["intent"]
        
        # Keyword matching
        context_keywords = set(context.get("keywords", []))
        agent_keywords = set(agent_rules.get("keywords", []))
        if context_keywords and agent_keywords:
            keyword_overlap = len(context_keywords.intersection(agent_keywords))
            keyword_score = keyword_overlap / max(len(context_keywords), len(agent_keywords))
            score += weights["keywords"] * keyword_score
        
        # Complexity matching (bonus for specialized agents on complex queries)
        if context.get("complexity") == "high" and agent_rules.get("priority", 2) == 1:
            score += weights["complexity"]
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _generate_reasoning(self, context: Dict[str, Any], agent: str, confidence: float) -> str:
        """Generate human-readable reasoning for routing decision"""
        domain = context.get("domain", "unknown")
        intent = context.get("intent", "unknown")
        
        if confidence > 0.8:
            return f"Strong match: Domain '{domain}' and intent '{intent}' clearly indicate {agent}"
        elif confidence > 0.6:
            return f"Good match: Context suggests {agent} based on domain '{domain}'"
        else:
            return f"Default routing: No strong match found, using {agent}"
    
    def get_routing_stats(self) -> Dict[str, Any]:
        """Get routing statistics"""
        if not self.routing_history:
            return {
                "total_routes": 0,
                "agent_distribution": {},
                "average_confidence": 0
            }
        
        agent_counts = {}
        total_confidence = 0
        
        for decision in self.routing_history:
            agent = decision["agent"]
            agent_counts[agent] = agent_counts.get(agent, 0) + 1
            total_confidence += decision["confidence"]
        
        return {
            "total_routes": len(self.routing_history),
            "agent_distribution": agent_counts,
            "average_confidence": round(total_confidence / len(self.routing_history), 3)
        }
    
    def add_custom_rule(self, agent_name: str, rule: Dict[str, Any]):
        """Add or update custom routing rule"""
        self.rules["agents"][agent_name] = rule
        print(f"✅ Added/Updated rule for {agent_name}")
    
    def save_rules(self, path: str = None):
        """Save current rules to JSON file"""
        save_path = path or self.rules_path
        try:
            with open(save_path, 'w') as f:
                json.dump(self.rules, f, indent=2)
            print(f"✅ Rules saved to {save_path}")
        except Exception as e:
            print(f"❌ Error saving rules: {e}")


# Demo/Testing
if __name__ == "__main__":
    print("\n" + "="*80)
    print("ROUTER MODULE - STANDALONE TEST")
    print("="*80 + "\n")
    
    # Initialize router
    router = PromptRouter()
    
    # Test contexts
    test_contexts = [
        {
            "original_prompt": "Help me write Python code",
            "intent": "technical_assistance",
            "domain": "coding",
            "keywords": ["code", "python", "programming"],
            "complexity": "medium"
        },
        {
            "original_prompt": "Create a marketing campaign",
            "intent": "business_strategy",
            "domain": "marketing",
            "keywords": ["marketing", "campaign"],
            "complexity": "high"
        },
        {
            "original_prompt": "I need help with login",
            "intent": "customer_support",
            "domain": "support",
            "keywords": ["help", "issue"],
            "complexity": "low"
        }
    ]
    
    # Test routing
    for i, context in enumerate(test_contexts, 1):
        print(f"\n{'─'*80}")
        print(f"TEST CASE {i}")
        print(f"{'─'*80}\n")
        print(f"Context: {context['original_prompt']}")
        
        decision = router.route(context)
        
        input("\nPress Enter for next test...\n")
    
    # Show stats
    print("\n" + "="*80)
    print("ROUTING STATISTICS")
    print("="*80 + "\n")
    stats = router.get_routing_stats()
    print(json.dumps(stats, indent=2))