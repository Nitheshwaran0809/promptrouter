"""
Multi-Agent Collaboration Handler
Routes complex queries to multiple agents and combines responses
"""

from typing import Dict, List, Any, Tuple
import importlib
import re

class MultiAgentHandler:
    """Handles queries that require multiple agents"""
    
    def __init__(self, router, agents):
        self.router = router
        self.agents = agents
        
        # Define patterns that require multiple agents
        self.multi_agent_patterns = {
            # Pattern: (keywords, agents_needed, description)
            'web_dev_marketing': {
                'keywords': ['website', 'marketing', 'web', 'promote'],
                'agents': ['coding_agent', 'marketing_agent', 'ux_agent'],
                'description': 'Building and marketing a website'
            },
            'data_analytics_deploy': {
                'keywords': ['data', 'analytics', 'deploy', 'dashboard'],
                'agents': ['data_science_agent', 'devops_agent', 'ux_agent'],
                'description': 'Data analytics with deployment'
            },
            'code_test_deploy': {
                'keywords': ['code', 'test', 'deploy', 'ci/cd'],
                'agents': ['coding_agent', 'qa_agent', 'devops_agent'],
                'description': 'Full development lifecycle'
            },
            'design_develop': {
                'keywords': ['design', 'develop', 'ui', 'code'],
                'agents': ['ux_agent', 'coding_agent'],
                'description': 'Design and development'
            },
            'research_develop': {
                'keywords': ['research', 'develop', 'innovation', 'code'],
                'agents': ['rnd_agent', 'coding_agent'],
                'description': 'Research and development'
            },
            'marketing_analytics': {
                'keywords': ['marketing', 'analytics', 'data', 'campaign'],
                'agents': ['marketing_agent', 'data_science_agent'],
                'description': 'Marketing with data analytics'
            },
            'recipe_nutrition': {
                'keywords': ['recipe', 'nutrition', 'health', 'analysis'],
                'agents': ['recipe_agent', 'data_science_agent'],
                'description': 'Recipe with nutritional analysis'
            },
            'project_management_dev': {
                'keywords': ['project', 'manage', 'development', 'timeline'],
                'agents': ['pm_agent', 'coding_agent', 'devops_agent'],
                'description': 'Project management for development'
            }
        }
    
    def requires_multiple_agents(self, context: Dict, prompt: str) -> Tuple[bool, List[str], str]:
        """Check if query needs multiple agents"""
        keywords = context.get('keywords', [])
        prompt_lower = prompt.lower()
        
        # Combine context keywords with prompt analysis
        all_keywords = keywords + prompt_lower.split()
        
        for pattern_name, pattern_info in self.multi_agent_patterns.items():
            pattern_keywords = pattern_info['keywords']
            
            # Check if at least 2 keywords from the pattern are present
            matches = sum(1 for keyword in pattern_keywords 
                         if any(keyword in word for word in all_keywords))
            
            if matches >= 2:
                return True, pattern_info['agents'], pattern_info['description']
        
        # Check for explicit multi-agent requests
        multi_indicators = [
            'multiple', 'both', 'combine', 'integrate', 'full solution',
            'end-to-end', 'complete system', 'comprehensive'
        ]
        
        if any(indicator in prompt_lower for indicator in multi_indicators):
            # Try to identify relevant agents based on context
            domain = context.get('domain', '')
            if domain in ['coding', 'development']:
                return True, ['coding_agent', 'qa_agent', 'devops_agent'], 'Complete development solution'
            elif domain == 'marketing':
                return True, ['marketing_agent', 'data_science_agent', 'ux_agent'], 'Comprehensive marketing solution'
        
        return False, [], ""
    
    def execute_multi_agent(self, prompt: str, context: Dict, agent_names: List[str]) -> Dict:
        """Execute multiple agents and combine their responses"""
        responses = []
        
        for agent_name in agent_names:
            try:
                agent_module = self.agents.get(agent_name)
                if agent_module and hasattr(agent_module, 'respond'):
                    # Create agent-specific context
                    agent_context = context.copy()
                    agent_context['multi_agent_mode'] = True
                    agent_context['collaborating_agents'] = agent_names
                    
                    response = agent_module.respond(prompt, agent_context)
                    responses.append(response)
                    print(f"✅ Multi-agent: {agent_name} executed successfully")
                else:
                    print(f"⚠️ Multi-agent: {agent_name} not available")
            except Exception as e:
                print(f"❌ Multi-agent error with {agent_name}: {e}")
                responses.append({
                    "agent": agent_name,
                    "status": "error",
                    "message": f"Agent {agent_name} failed: {str(e)}"
                })
        
        return self.combine_responses(responses, prompt)
    
    def combine_responses(self, responses: List[Dict], original_prompt: str) -> Dict:
        """Combine multiple agent responses intelligently"""
        successful_responses = [r for r in responses if r.get('status') == 'success']
        
        if not successful_responses:
            return {
                "agent": "multi_agent_collaboration",
                "status": "error",
                "message": "All agents failed to respond",
                "agents_involved": [r.get('agent', 'unknown') for r in responses]
            }
        
        combined = {
            "agent": "multi_agent_collaboration",
            "status": "success",
            "agents_involved": [r['agent'] for r in successful_responses],
            "collaboration_type": "sequential",
            "original_prompt": original_prompt,
            "combined_message": self._create_combined_message(successful_responses),
            "individual_responses": successful_responses,
            "summary": self._create_summary(successful_responses),
            "next_steps": self._generate_next_steps(successful_responses)
        }
        
        return combined
    
    def _create_combined_message(self, responses: List[Dict]) -> str:
        """Create a cohesive combined message"""
        message = f"""
🤖 **MULTI-AGENT COLLABORATION RESPONSE**

This complex query has been handled by {len(responses)} specialized agents working together to provide you with a comprehensive solution.

"""
        
        for i, resp in enumerate(responses, 1):
            agent_name = resp.get('agent', 'Unknown Agent')
            agent_display = agent_name.replace('_', ' ').title()
            
            message += f"""
{'='*80}
🎯 **PART {i}: {agent_display}**
{'='*80}

{resp.get('message', 'No response provided')}

"""
            
            # Add suggestions if available
            if resp.get('suggestions'):
                message += f"""
💡 **{agent_display} Suggestions:**
"""
                for suggestion in resp['suggestions']:
                    message += f"• {suggestion}\n"
                message += "\n"
        
        return message
    
    def _create_summary(self, responses: List[Dict]) -> str:
        """Create a summary of the collaboration"""
        agents = [r.get('agent', '').replace('_', ' ').title() for r in responses]
        
        summary = f"""
**Collaboration Summary:**
• **Agents Involved:** {', '.join(agents)}
• **Total Responses:** {len(responses)}
• **Approach:** Sequential agent execution with integrated results
• **Coverage:** Each agent contributed their specialized expertise to different aspects of your query
"""
        return summary
    
    def _generate_next_steps(self, responses: List[Dict]) -> List[str]:
        """Generate next steps based on all agent responses"""
        next_steps = []
        
        # Collect suggestions from all agents
        all_suggestions = []
        for resp in responses:
            if resp.get('suggestions'):
                all_suggestions.extend(resp['suggestions'])
        
        # Create integrated next steps
        next_steps = [
            "Review each agent's specialized response for detailed guidance",
            "Consider the integrated approach combining all expert recommendations",
            "Implement solutions in the order suggested by the collaboration",
            "Test and validate each component as you build the complete solution"
        ]
        
        # Add unique suggestions
        unique_suggestions = list(set(all_suggestions))[:3]  # Top 3 unique suggestions
        next_steps.extend(unique_suggestions)
        
        return next_steps


# Example usage and testing
if __name__ == "__main__":
    print("Multi-Agent Handler - Test Mode")
    
    # Test patterns
    test_cases = [
        {
            "prompt": "Build a marketing website with analytics dashboard",
            "context": {"keywords": ["website", "marketing", "analytics"], "domain": "coding"}
        },
        {
            "prompt": "Create a complete development pipeline with testing and deployment",
            "context": {"keywords": ["development", "testing", "deployment"], "domain": "devops"}
        },
        {
            "prompt": "Design and develop a mobile app interface",
            "context": {"keywords": ["design", "develop", "mobile", "interface"], "domain": "ux"}
        }
    ]
    
    # Mock router and agents for testing
    class MockRouter:
        pass
    
    class MockAgent:
        def respond(self, prompt, context):
            return {
                "agent": "test_agent",
                "status": "success",
                "message": f"Mock response for: {prompt[:50]}..."
            }
    
    mock_agents = {
        "coding_agent": MockAgent(),
        "marketing_agent": MockAgent(),
        "ux_agent": MockAgent()
    }
    
    handler = MultiAgentHandler(MockRouter(), mock_agents)
    
    for test in test_cases:
        print(f"\n{'='*60}")
        print(f"Testing: {test['prompt']}")
        print(f"{'='*60}")
        
        needs_multi, agents, description = handler.requires_multiple_agents(
            test['context'], test['prompt']
        )
        
        print(f"Needs Multi-Agent: {needs_multi}")
        if needs_multi:
            print(f"Agents: {agents}")
            print(f"Description: {description}")
