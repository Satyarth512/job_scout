import json
from litellm import completion
from .config import LLM_API_KEY, LLM_API_BASE, LLM_MODEL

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
                model=f"openai/{LLM_MODEL}", 
                api_key=LLM_API_KEY,
                api_base=LLM_API_BASE,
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
                model=f"openai/{LLM_MODEL}", 
                api_key=LLM_API_KEY,
                api_base=LLM_API_BASE,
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
                "top_missing_skills": ["Skill1", "Skill2"],
                "summary": "Executive summary text...",
                "suggested_projects": [
                    {{
                        "title": "Project Name",
                        "description": "What to build...",
                        "tech_stack": "Tools to use"
                    }}
                ]
            }}
            """
            
            response = completion(
                model=f"openai/{LLM_MODEL}", 
                api_key=LLM_API_KEY,
                api_base=LLM_API_BASE,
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
                "top_missing_skills": [],
                "summary": "Could not analyze gaps at this time.",
                "suggested_projects": []
            }

    @staticmethod
    def tailor_resume(resume_text, job_role, company, match_reason):
        """
        Rewrites the resume to align with specific job details using LiteLLM.
        """
        prompt = f"""
        You are an expert Resume Writer and ATS Optimizer.
        
        Target Job:
        - Role: {job_role}
        - Company: {company}
        - Key Matching Factors: {match_reason}
        
        My Current Resume Content:
        "{resume_text[:3000]}"... (truncated if too long)
        
        Task:
        Rewrite my resume content to specifically target this job. 
        1. Emphasize the skills mentioned in the 'Key Matching Factors'.
        2. Adjust the Professional Summary to mention ability to contribute to {company}.
        3. Tweak 2-3 bullet points in 'Experience' to use keywords from the 'Key Matching Factors'.
        
        Output the result in clean Markdown format. 
        Do not add preamble or conversational filler. Start directly with the Markdown resume.
        """
        
        try:
            response = completion(
                model=f"openai/{LLM_MODEL}", 
                api_key=LLM_API_KEY,
                api_base=LLM_API_BASE,
                messages=[
                    {"role": "system", "content": "You are an expert resume writer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error tailoring resume: {str(e)}"

    @staticmethod
    def generate_research_summary(company_name, raw_data):
        """
        Summarizes raw search findings into a candidate cheat sheet.
        """
        prompt = f"""
        You are an elite Job Interview Coach.
        I am interviewing with **{company_name}**.
        Here is unstructured gathered data from the web:
        
        "{raw_data[:4000]}"
        
        Task:
        Create a "Company Intelligence Cheat Sheet" for me in Markdown.
        Include:
        1. **What they do**: One clear sentence.
        2. **Recent News/Funding**: Any mentions of Series A/B/C or new products.
        3. **Tech Stack Clues**: Inference on what they use based on the text.
        4. **Culture/Values**: Keywords found.
        5. **Ice Breaker**: One smart question I can ask the interviewer based on this news.
        
        If data is scarce, make reasonable inferences but note them.
        Keep it concise and bulleted.
        """
        
        try:
            response = completion(
                model=f"openai/{LLM_MODEL}", 
                api_key=LLM_API_KEY,
                api_base=LLM_API_BASE,
                messages=[
                    {"role": "system", "content": "You are a helpful researcher."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error generating research: {str(e)}"
