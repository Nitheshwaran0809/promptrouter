"""
Conversation Memory System
Maintains context across multiple user queries for better routing and personalization
"""

from collections import deque, defaultdict
from typing import Dict, List, Any, Optional
import time
import json
from datetime import datetime, timedelta

class ConversationMemory:
    """Stores and manages conversation history with intelligent context enhancement"""
    
    def __init__(self, max_history: int = 50, session_timeout: int = 3600):
        self.history = deque(maxlen=max_history)
        self.session_start = time.time()
        self.session_timeout = session_timeout  # 1 hour default
        self.user_preferences = defaultdict(int)
        self.domain_patterns = defaultdict(int)
        self.success_patterns = defaultdict(list)
        self.recent_context = {}
        
    def add_interaction(self, prompt: str, context: Dict, response: Dict, processing_time: float = 0):
        """Store an interaction with comprehensive metadata"""
        interaction = {
            "id": len(self.history) + 1,
            "timestamp": time.time(),
            "datetime": datetime.now().isoformat(),
            "prompt": prompt,
            "context": context,
            "response": response,
            "agent_used": response.get('agent'),
            "confidence": response.get('confidence', 0),
            "success": response.get('status') == 'success',
            "processing_time": processing_time,
            "domain": context.get('domain'),
            "intent": context.get('intent'),
            "complexity": context.get('complexity'),
            "keywords": context.get('keywords', [])
        }
        
        self.history.append(interaction)
        self._update_patterns(interaction)
        self._update_recent_context(interaction)
        
        print(f"💾 Memory: Stored interaction #{interaction['id']} - {response.get('agent')}")
    
    def _update_patterns(self, interaction: Dict):
        """Update user patterns and preferences"""
        agent = interaction['agent_used']
        domain = interaction['domain']
        success = interaction['success']
        
        if agent:
            self.user_preferences[agent] += 1
            
        if domain:
            self.domain_patterns[domain] += 1
            
        # Track successful patterns
        if success and agent:
            pattern_key = f"{domain}_{agent}"
            self.success_patterns[pattern_key].append({
                'confidence': interaction['confidence'],
                'processing_time': interaction['processing_time'],
                'timestamp': interaction['timestamp']
            })
    
    def _update_recent_context(self, interaction: Dict):
        """Update recent context for quick access"""
        self.recent_context = {
            'last_domain': interaction['domain'],
            'last_agent': interaction['agent_used'],
            'last_intent': interaction['intent'],
            'last_keywords': interaction['keywords'],
            'last_success': interaction['success'],
            'session_interactions': len(self.history)
        }
    
    def get_context_enhancement(self, current_context: Dict) -> Dict:
        """Enhance routing based on conversation history"""
        if not self.history:
            return {"memory_enhancement": "no_history"}
        
        enhancement = {
            "memory_enhancement": "active",
            "session_info": self._get_session_info(),
            "user_patterns": self._analyze_user_patterns(),
            "contextual_boost": self._get_contextual_boost(current_context),
            "recommendations": self._get_agent_recommendations(current_context)
        }
        
        return enhancement
    
    def _get_session_info(self) -> Dict:
        """Get current session information"""
        session_duration = time.time() - self.session_start
        recent_interactions = list(self.history)[-5:]  # Last 5 interactions
        
        return {
            "duration_minutes": round(session_duration / 60, 1),
            "total_interactions": len(self.history),
            "recent_agents": [i['agent_used'] for i in recent_interactions if i['agent_used']],
            "recent_domains": [i['domain'] for i in recent_interactions if i['domain']],
            "avg_confidence": self._calculate_avg_confidence(recent_interactions),
            "success_rate": self._calculate_success_rate(recent_interactions)
        }
    
    def _analyze_user_patterns(self) -> Dict:
        """Analyze user behavior patterns"""
        if not self.history:
            return {}
        
        # Most used agent
        preferred_agent = max(self.user_preferences.items(), key=lambda x: x[1])[0] if self.user_preferences else None
        
        # Most common domain
        preferred_domain = max(self.domain_patterns.items(), key=lambda x: x[1])[0] if self.domain_patterns else None
        
        # Time patterns
        hours = [datetime.fromtimestamp(i['timestamp']).hour for i in self.history]
        most_active_hour = max(set(hours), key=hours.count) if hours else None
        
        # Complexity preferences
        complexities = [i['complexity'] for i in self.history if i['complexity']]
        preferred_complexity = max(set(complexities), key=complexities.count) if complexities else None
        
        return {
            "preferred_agent": preferred_agent,
            "preferred_domain": preferred_domain,
            "most_active_hour": most_active_hour,
            "preferred_complexity": preferred_complexity,
            "agent_usage": dict(self.user_preferences),
            "domain_usage": dict(self.domain_patterns)
        }
    
    def _get_contextual_boost(self, current_context: Dict) -> Dict:
        """Provide contextual boost based on recent history"""
        recent = list(self.history)[-3:]  # Last 3 interactions
        
        if not recent:
            return {}
        
        # Check for domain continuity
        current_domain = current_context.get('domain')
        recent_domains = [i['domain'] for i in recent if i['domain']]
        domain_continuity = current_domain in recent_domains
        
        # Check for related keywords
        current_keywords = set(current_context.get('keywords', []))
        recent_keywords = set()
        for i in recent:
            recent_keywords.update(i.get('keywords', []))
        
        keyword_overlap = len(current_keywords.intersection(recent_keywords))
        
        # Check for agent success patterns
        successful_agents = [i['agent_used'] for i in recent if i['success'] and i['agent_used']]
        
        return {
            "domain_continuity": domain_continuity,
            "keyword_overlap_count": keyword_overlap,
            "recent_successful_agents": successful_agents,
            "context_similarity": self._calculate_context_similarity(current_context, recent)
        }
    
    def _get_agent_recommendations(self, current_context: Dict) -> List[Dict]:
        """Get agent recommendations based on history"""
        recommendations = []
        
        # Based on success patterns
        current_domain = current_context.get('domain')
        if current_domain:
            for pattern_key, successes in self.success_patterns.items():
                if current_domain in pattern_key:
                    avg_confidence = sum(s['confidence'] for s in successes) / len(successes)
                    avg_time = sum(s['processing_time'] for s in successes) / len(successes)
                    
                    agent = pattern_key.split('_', 1)[1]
                    recommendations.append({
                        "agent": agent,
                        "reason": "historical_success",
                        "avg_confidence": round(avg_confidence, 3),
                        "avg_processing_time": round(avg_time, 3),
                        "success_count": len(successes)
                    })
        
        # Sort by success count and confidence
        recommendations.sort(key=lambda x: (x['success_count'], x['avg_confidence']), reverse=True)
        
        return recommendations[:3]  # Top 3 recommendations
    
    def _calculate_context_similarity(self, current_context: Dict, recent_interactions: List[Dict]) -> float:
        """Calculate similarity between current and recent contexts"""
        if not recent_interactions:
            return 0.0
        
        current_keywords = set(current_context.get('keywords', []))
        current_domain = current_context.get('domain')
        current_intent = current_context.get('intent')
        
        similarities = []
        for interaction in recent_interactions:
            score = 0
            
            # Keyword similarity
            interaction_keywords = set(interaction.get('keywords', []))
            if current_keywords and interaction_keywords:
                keyword_sim = len(current_keywords.intersection(interaction_keywords)) / len(current_keywords.union(interaction_keywords))
                score += keyword_sim * 0.5
            
            # Domain match
            if current_domain == interaction.get('domain'):
                score += 0.3
            
            # Intent match
            if current_intent == interaction.get('intent'):
                score += 0.2
            
            similarities.append(score)
        
        return round(sum(similarities) / len(similarities), 3)
    
    def _calculate_avg_confidence(self, interactions: List[Dict]) -> float:
        """Calculate average confidence from interactions"""
        confidences = [i['confidence'] for i in interactions if i['confidence']]
        return round(sum(confidences) / len(confidences), 3) if confidences else 0.0
    
    def _calculate_success_rate(self, interactions: List[Dict]) -> float:
        """Calculate success rate from interactions"""
        if not interactions:
            return 0.0
        successes = sum(1 for i in interactions if i['success'])
        return round((successes / len(interactions)) * 100, 1)
    
    def get_conversation_summary(self) -> Dict:
        """Get comprehensive conversation summary"""
        if not self.history:
            return {"status": "no_history", "message": "No conversation history available"}
        
        session_duration = time.time() - self.session_start
        agents_used = [i['agent_used'] for i in self.history if i['agent_used']]
        domains_explored = [i['domain'] for i in self.history if i['domain']]
        
        # Calculate statistics
        total_interactions = len(self.history)
        unique_agents = len(set(agents_used))
        unique_domains = len(set(domains_explored))
        overall_success_rate = self._calculate_success_rate(list(self.history))
        
        # Most productive agent
        most_used_agent = max(set(agents_used), key=agents_used.count) if agents_used else None
        
        # Recent activity
        recent_activity = list(self.history)[-5:]
        
        return {
            "status": "active",
            "session_duration_minutes": round(session_duration / 60, 1),
            "total_interactions": total_interactions,
            "unique_agents_used": unique_agents,
            "unique_domains_explored": unique_domains,
            "overall_success_rate": overall_success_rate,
            "most_used_agent": most_used_agent,
            "recent_activity": [
                {
                    "prompt": i['prompt'][:100] + "..." if len(i['prompt']) > 100 else i['prompt'],
                    "agent": i['agent_used'],
                    "success": i['success'],
                    "timestamp": i['datetime']
                }
                for i in recent_activity
            ],
            "user_preferences": dict(self.user_preferences),
            "domain_distribution": dict(self.domain_patterns)
        }
    
    def clear_old_sessions(self):
        """Clear old session data if timeout exceeded"""
        current_time = time.time()
        if current_time - self.session_start > self.session_timeout:
            print("🔄 Memory: Session timeout - starting new session")
            self.session_start = current_time
            # Keep history but reset session-specific data
            self.recent_context = {}
    
    def export_history(self) -> str:
        """Export conversation history as JSON"""
        export_data = {
            "export_timestamp": datetime.now().isoformat(),
            "session_start": datetime.fromtimestamp(self.session_start).isoformat(),
            "total_interactions": len(self.history),
            "history": list(self.history),
            "user_preferences": dict(self.user_preferences),
            "domain_patterns": dict(self.domain_patterns)
        }
        
        return json.dumps(export_data, indent=2, default=str)


# Example usage and testing
if __name__ == "__main__":
    print("Conversation Memory - Test Mode")
    
    # Create memory instance
    memory = ConversationMemory(max_history=10)
    
    # Simulate some interactions
    test_interactions = [
        {
            "prompt": "Help me write a Python function",
            "context": {"domain": "coding", "intent": "technical_assistance", "keywords": ["python", "function"]},
            "response": {"agent": "coding_agent", "status": "success", "confidence": 0.9}
        },
        {
            "prompt": "Create a marketing campaign",
            "context": {"domain": "marketing", "intent": "business_strategy", "keywords": ["marketing", "campaign"]},
            "response": {"agent": "marketing_agent", "status": "success", "confidence": 0.85}
        },
        {
            "prompt": "Debug my Python code",
            "context": {"domain": "coding", "intent": "technical_assistance", "keywords": ["python", "debug"]},
            "response": {"agent": "coding_agent", "status": "success", "confidence": 0.92}
        }
    ]
    
    # Add interactions
    for interaction in test_interactions:
        memory.add_interaction(
            interaction["prompt"],
            interaction["context"],
            interaction["response"],
            processing_time=0.5
        )
    
    # Test context enhancement
    new_context = {"domain": "coding", "keywords": ["python", "optimization"]}
    enhancement = memory.get_context_enhancement(new_context)
    
    print(f"\n{'='*60}")
    print("Context Enhancement:")
    print(json.dumps(enhancement, indent=2))
    
    # Test conversation summary
    summary = memory.get_conversation_summary()
    print(f"\n{'='*60}")
    print("Conversation Summary:")
    print(json.dumps(summary, indent=2))
