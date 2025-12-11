import json
from litellm import completion
from .config import MINIMAX_API_KEY, MINIMAX_API_BASE, MINIMAX_MODEL

class LLMService:
    @staticmethod
    def get_job_judgment(job_text, profile_text, company_name, hiring_manager_name="Hiring Manager"):
        try:
            prompt = f"""
            You are a smart career assistant helping me find a job.
            
            User Context:
            - Current Role: Software Engineer in an AI company.
            - Experience: ~3 years.
            - Target Role: SDE 2 / Senior Backend Engineer.
            - Tech Stack: Python, Backend, AWS, AI Agents.
            - Expected Salary: 30-32 LPA (Indian Rupees).
            - Preference: Remote jobs preferred.
            - STRICT FILTER 1: AUTO-REJECT these companies: Turing, Cognizant, TCS (Tata Consultancy Services), Infosys, Wipro, HCL, Capgemini, LTIMindtree, Tech Mahindra.
            - STRICT FILTER 2: Avoid general "Software Solutions", "IT Services", "Consultancy", or "Staffing" companies.
            - Focus: Product-based companies are preferred.
            - Note: AI/ML focus is a huge plus, but NOT mandatory.

            User Resume:
            {profile_text[:2000]}
            
            Job Description (Company: {company_name}):
            {job_text[:3000]}
            
            Hiring Manager: {hiring_manager_name}
            
            Task:
            1. Check if company is a Service/Consultancy firm (Reject if yes).
            2. Evaluate suitability based on resume and salary.
            3. Identify KEY missing skills/technologies that prevented a higher score.
            4. Draft a cold message. IMPORTANT: Start the message with "Dear {hiring_manager_name}," or "Hi {hiring_manager_name}," using the actual name provided above. do NOT use placeholders like "[Hiring Manager Name]" in these brackets. Use the real name or "Hiring Team" if the name is generic.
            CRITICAL: Do not mention the expected salary or compensation in the cold message. Keep it focused on value and skills.
            
            Return ONLY valid JSON:
            {{
                "suitable": boolean,
                "score": integer (0-100),
                "reason": "concise explanation",
                "missing_skills": ["Skill1", "Skill2"],
                "is_remote": boolean,
                "is_ai_company": boolean,
                "cold_message": "Draft message content here..."
            }}
            """
            
            response = completion(
                model=f"anthropic/{MINIMAX_MODEL}", 
                api_key=MINIMAX_API_KEY,
                api_base=MINIMAX_API_BASE,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that outputs JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            content = response.choices[0].message.content.strip()
            
            # Clean up potential markdown formatting
            if content.startswith("```json"): content = content[7:]
            if content.startswith("```"): content = content[3:]
            if content.endswith("```"): content = content[:-3]
            
            return json.loads(content.strip())
            
        except Exception as e:
            print(f"LLM Error: {e}")
            return {
                "suitable": False, 
                "score": 0, 
                "reason": f"Error: {str(e)}", 
                "is_remote": False, 
                "is_ai_company": False, 
                "cold_message": ""
            }

    @staticmethod
    def suggest_search_keywords(resume_text):
        """
        Ask LLM to generate the best 5 LinkedIn search keywords/titles based on the resume.
        """
        try:
            prompt = f"""
            Analyze this resume and provide the top 5 most effective LinkedIn Job Search Keywords 
            to find relevant roles (e.g. "Senior Backend Engineer", "AI Engineer", etc.).
            Return ONLY a JSON array of strings. Example: ["Keyword1", "Keyword2"]
            
            Resume:
            {resume_text[:2000]}
            """
            
            response = completion(
                model=f"anthropic/{MINIMAX_MODEL}", 
                api_key=MINIMAX_API_KEY,
                api_base=MINIMAX_API_BASE,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant. Return only JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5
            )
            
            content = response.choices[0].message.content.strip()
            # Clean formatting
            if content.startswith("```json"): content = content[7:]
            if content.startswith("```"): content = content[3:]
            if content.endswith("```"): content = content[:-3]
            
            return json.loads(content.strip())
        except Exception as e:
            print(f"Error generating keywords: {e}")
            # Fallback
            return ["Backend Engineer", "Software Engineer", "Python Developer"]

    @staticmethod
    def analyze_skills_gap(missing_skills_list):
        """
        Analyze the list of missing skills and generate a summary + project ideas.
        """
        try:
            # Join the raw list into a single string context
            skills_context = ", ".join(missing_skills_list)
            
            prompt = f"""
            I have been applying for Senior Backend/AI Engineer roles. 
            Here is a raw list of "Missing Skills" collected from job descriptions where I wasn't a perfect match:
            "{skills_context[:3000]}"
            
            Task:
            1. Filter OUT legacy skills (e.g., PHP, jQuery, SVN) and basic tools (e.g., Jira, Excel).
            2. Identify the Top 5 MOST CUTTING-EDGE & HIGH-DEMAND skills I am missing (e.g., GenAI Agents, Rust, Kubernetes, Vector DBs, System Design).
            3. Write a brief executive summary focusing on modern tech trends.
            4. Propose 3 "Portfolio Projects" that strictly use modern, impressive stacks (e.g., building an Agentic Workflow, Real-time RAG pipeline).
            
            Return ONLY valid JSON:
            {{
                "top_gaps": ["Cutting-Edge Skill 1", "Modern Skill 2", ...],
                "summary": "Executive summary text...",
                "projects": [
                    {{
                        "title": "Project Name",
                        "description": "What to build...",
                        "tech_stack": "Tools to use"
                    }},
                     ...
                ]
            }}
            """
            
            response = completion(
                model=f"anthropic/{MINIMAX_MODEL}", 
                api_key=MINIMAX_API_KEY,
                api_base=MINIMAX_API_BASE,
                messages=[
                    {"role": "system", "content": "You are a career coach. Return only JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            content = response.choices[0].message.content.strip()
            if content.startswith("```json"): content = content[7:]
            if content.startswith("```"): content = content[3:]
            if content.endswith("```"): content = content[:-3]
            
            return json.loads(content.strip())
        except Exception as e:
            print(f"Error analyzing gaps: {e}")
            return {
                "top_gaps": [],
                "summary": "Could not analyze gaps at this time.",
                "projects": []
            }
