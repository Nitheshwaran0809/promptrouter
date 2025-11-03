"""
Main Integration Module
Combines extractor, router, and agents into a unified system
"""

import json
import importlib
import time
from typing import Dict, Any
from extractor import extract_context
from router import PromptRouter
from multi_agent_handler import MultiAgentHandler
from conversation_memory import ConversationMemory


class PromptRoutingSystem:
    """Complete prompt routing system"""
    
    def __init__(self, rules_path: str = "rules.json"):
        """Initialize the routing system with advanced features"""
        self.router = PromptRouter(rules_path)
        self.agents = {}
        self._load_agents()
        
        # Initialize new advanced features
        self.multi_agent_handler = MultiAgentHandler(self.router, self.agents)
        self.conversation_memory = ConversationMemory(max_history=100)
        
        print("🧠 Advanced Features Initialized:")
        print("  ✅ Multi-Agent Collaboration")
        print("  ✅ Conversation Memory & Context")
    
    def _load_agents(self):
        """Dynamically load all agent modules"""
        agent_names = [
            "coding_agent",
            "marketing_agent",
            "recipe_agent",
            "rnd_agent",
            "ux_agent",
            "data_science_agent",
            "support_agent",
            "qa_agent",
            "devops_agent",
            "pm_agent"
        ]
        
        for agent_name in agent_names:
            try:
                # Load actual agent modules
                agent_module = importlib.import_module(f"agents.{agent_name}")
                self.agents[agent_name] = agent_module
                print(f"✅ Loaded: {agent_name}")
            except Exception as e:
                print(f"❌ Failed to load {agent_name}: {e}")
                # Keep a placeholder for failed agents
                self.agents[agent_name] = None
    
    def process_prompt(self, user_prompt: str, user_id: str = "default") -> Dict[str, Any]:
        """
        Advanced workflow with multi-agent collaboration and memory
        
        Args:
            user_prompt: Raw user input
            user_id: User identifier for memory tracking
            
        Returns:
            Complete response with all metadata
        """
        start_time = time.time()
        
        print("="*80)
        print("🚀 ADVANCED PROMPT ROUTING SYSTEM - PROCESSING REQUEST")
        print("="*80)
        print()
        
        # Step 1: Extract context with memory enhancement
        print("📍 STEP 1: CONTEXT EXTRACTION & MEMORY ENHANCEMENT")
        print("-"*80)
        context = extract_context(user_prompt)
        
        # Enhance context with conversation memory
        memory_enhancement = self.conversation_memory.get_context_enhancement(context)
        context['memory_enhancement'] = memory_enhancement
        
        print(f"🧠 Memory Enhancement Applied:")
        if memory_enhancement.get('user_patterns', {}).get('preferred_agent'):
            print(f"   • Preferred Agent: {memory_enhancement['user_patterns']['preferred_agent']}")
        if memory_enhancement.get('contextual_boost', {}).get('domain_continuity'):
            print(f"   • Domain Continuity Detected")
        print()
        
        # Step 2: Check for multi-agent collaboration (only if enabled)
        print("📍 STEP 2: MULTI-AGENT ANALYSIS")
        print("-"*80)
        
        # Check if multi-agent is enabled in routing config
        multi_agent_enabled = self.router.rules.get('routing_config', {}).get('enable_multi_agent', False)
        max_agents = self.router.rules.get('routing_config', {}).get('max_agents', 1)
        
        if multi_agent_enabled and max_agents > 1:
            needs_multi_agent, required_agents, collaboration_desc = self.multi_agent_handler.requires_multiple_agents(context, user_prompt)
        else:
            needs_multi_agent = False
            required_agents = []
            collaboration_desc = "Multi-agent disabled in configuration"
            print("🔒 Multi-agent collaboration disabled in routing config")
        
        if needs_multi_agent:
            print(f"🤝 Multi-Agent Collaboration Required!")
            print(f"   • Description: {collaboration_desc}")
            print(f"   • Agents: {', '.join(required_agents)}")
            print()
            
            # Execute multi-agent collaboration
            agent_response = self.multi_agent_handler.execute_multi_agent(user_prompt, context, required_agents)
            routing_decision = {
                "agent": "multi_agent_collaboration",
                "confidence": 0.95,
                "collaboration_type": "multi_agent",
                "agents_involved": required_agents,
                "reasoning": f"Multi-agent collaboration: {collaboration_desc}"
            }
        else:
            # Step 3: Standard intelligent routing
            print("📍 STEP 3: INTELLIGENT ROUTING")
            print("-"*80)
            routing_decision = self.router.route(context)
            
            # Apply memory-based adjustments
            if memory_enhancement.get('recommendations'):
                print("🧠 Applying memory-based recommendations...")
                for rec in memory_enhancement['recommendations'][:2]:  # Top 2 recommendations
                    print(f"   • {rec['agent']}: {rec['reason']} (confidence: {rec['avg_confidence']})")
            
            # Step 4: Execute single agent
            print("📍 STEP 4: AGENT EXECUTION")
            print("-"*80)
            agent_name = routing_decision["agent"]
            print(f"🤖 Executing Agent: {agent_name}")
            print()
            
            # Execute the actual agent
            try:
                agent_module = self.agents.get(agent_name)
                if agent_module and hasattr(agent_module, 'respond'):
                    agent_response = agent_module.respond(user_prompt, context)
                    print(f"✅ Agent {agent_name} executed successfully")
                else:
                    # Fallback to simulated response if agent not available
                    agent_response = self._simulate_agent_response(agent_name, user_prompt, context)
                    print(f"⚠️ Using fallback response for {agent_name}")
            except Exception as e:
                print(f"❌ Agent execution error: {e}")
                agent_response = {
                    "agent": agent_name,
                    "status": "error",
                    "message": f"Agent execution failed: {e}",
                    "error_details": str(e)
                }
        
        # Step 5: Compile final response with advanced metadata
        processing_time = time.time() - start_time
        
        print("📍 STEP 5: RESPONSE COMPILATION & MEMORY STORAGE")
        print("-"*80)
        
        final_response = {
            "user_prompt": user_prompt,
            "user_id": user_id,
            "extracted_context": context,
            "routing_decision": routing_decision,
            "agent_response": agent_response,
            "processing_time": round(processing_time, 3),
            "timestamp": time.time(),
            "success": agent_response.get("status") == "success",
            "advanced_features": {
                "multi_agent_used": needs_multi_agent,
                "memory_enhanced": bool(memory_enhancement.get('memory_enhancement') == 'active'),
                "collaboration_type": routing_decision.get('collaboration_type', 'single_agent')
            }
        }
        
        # Store interaction in memory
        self.conversation_memory.add_interaction(
            user_prompt, context, agent_response, processing_time
        )
        
        print("✅ Processing complete with advanced features!")
        print(f"⏱️  Total processing time: {processing_time:.3f}s")
        print()
        print("="*80)
        print("📤 FINAL RESPONSE")
        print("="*80)
        if needs_multi_agent:
            print("🤝 Multi-Agent Collaboration Response Generated")
            print(f"Agents: {', '.join(required_agents)}")
        else:
            print(f"🤖 Single Agent Response: {agent_response.get('agent', 'Unknown')}")
        print("\n" + "="*80 + "\n")
        
        return final_response
    
    def _simulate_agent_response(self, agent_name: str, prompt: str, context: Dict) -> Dict:
        """Simulate agent responses for demo"""
        # This would normally call the actual agent's respond() function
        # For demo, we return a structured response
        
        agent_responses = {
            "coding_agent": {
                "agent": "coding_agent",
                "status": "success",
                "message": "Code solution provided for your programming query.",
                "code_provided": True
            },
            "marketing_agent": {
                "agent": "marketing_agent",
                "status": "success",
                "message": "Marketing campaign strategy developed.",
                "campaign_included": True
            },
            "recipe_agent": {
                "agent": "recipe_agent",
                "status": "success",
                "message": "Detailed recipe provided with step-by-step instructions.",
                "recipe_provided": True
            }
        }
        
        return agent_responses.get(agent_name, {
            "agent": agent_name,
            "status": "success",
            "message": f"Response from {agent_name} for: {prompt}"
        })
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get comprehensive system statistics with advanced features"""
        base_stats = {
            "loaded_agents": len(self.agents),
            "agent_list": list(self.agents.keys()),
            "routing_stats": self.router.get_routing_stats()
        }
        
        # Add conversation memory stats
        memory_summary = self.conversation_memory.get_conversation_summary()
        
        # Add multi-agent collaboration stats
        multi_agent_stats = {
            "patterns_available": len(self.multi_agent_handler.multi_agent_patterns),
            "collaboration_types": list(self.multi_agent_handler.multi_agent_patterns.keys())
        }
        
        return {
            **base_stats,
            "conversation_memory": memory_summary,
            "multi_agent_collaboration": multi_agent_stats,
            "advanced_features_active": True
        }
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get detailed conversation summary"""
        return self.conversation_memory.get_conversation_summary()
    
    def export_conversation_history(self) -> str:
        """Export conversation history"""
        return self.conversation_memory.export_history()


# Demo execution
if __name__ == "__main__":
    print("\n" + "🌟"*40)
    print("         PROMPT ROUTING SYSTEM - DEMO")
    print("🌟"*40 + "\n")
    
    # Initialize system
    system = PromptRoutingSystem()
    
    # Test prompts
    test_prompts = [
        "Help me write a Python function to sort a list of dictionaries by age",
        "Create a marketing campaign for a new eco-friendly water bottle",
        "I need a chocolate cake recipe for 8 people",
        "How do I set up a CI/CD pipeline for my Node.js application?",
        "Design a user-friendly mobile app interface for a fitness tracker"
    ]
    
    print(f"📝 Testing with {len(test_prompts)} sample prompts...\n")
    
    for i, prompt in enumerate(test_prompts, 1):
        print(f"\n{'🔷'*40}")
        print(f"TEST CASE {i}/{len(test_prompts)}")
        print(f"{'🔷'*40}\n")
        
        result = system.process_prompt(prompt)
        
        input("\n⏸️  Press Enter to continue to next test...\n")
    
    # Display system statistics
    print("\n" + "📊"*40)
    print("         SYSTEM STATISTICS")
    print("📊"*40 + "\n")
    
    stats = system.get_system_stats()
    print(json.dumps(stats, indent=2))
    
    print("\n" + "✨"*40)
    print("         DEMO COMPLETED SUCCESSFULLY")
    print("✨"*40 + "\n")