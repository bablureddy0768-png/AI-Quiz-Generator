import os
import json
import io
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract text content from PDF bytes using pypdf"""
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        print(f"📄 Extracted {len(text)} chars from PDF ({len(reader.pages)} pages)")
        return text.strip()
    except ImportError:
        # Fallback: try PyPDF2 if pypdf not installed
        try:
            import PyPDF2
            reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            print(f"📄 Extracted {len(text)} chars from PDF ({len(reader.pages)} pages)")
            return text.strip()
        except ImportError:
            raise ImportError("PDF library not found. Run: pip install pypdf")
    except Exception as e:
        print(f"❌ PDF extraction error: {e}")
        return ""


def generate_quiz(topic: str, difficulty: str, num_questions: int = 5):
    """Generate high-quality quiz using Groq AI (FREE & FAST!)"""
    
    prompt = f"""You are an expert quiz creator. Create a high-quality educational quiz about "{topic}" at {difficulty} difficulty.

STRICT REQUIREMENTS:
1. Generate exactly {num_questions} multiple choice questions
2. Each question MUST be directly related to {topic}
3. All 4 options must be realistic and plausible
4. Only ONE option is correct
5. Questions must test real knowledge and understanding
6. Avoid obvious/joke answers

DIFFICULTY GUIDELINES:
- easy: Basic concepts, foundational knowledge
- medium: Application and moderate depth
- hard: Advanced concepts, critical thinking

Return ONLY valid JSON in this EXACT format (no markdown, no explanation):
{{
    "quiz": [
        {{
            "question": "Your question here?",
            "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
            "answer": "Option 1",
            "explanation": "Brief explanation of why Option 1 is correct.",
            "difficulty": "{difficulty}"
        }}
    ]
}}

TOPIC: {topic}
DIFFICULTY: {difficulty}

Generate the quiz now:"""

    try:
        print(f"🤖 Generating {num_questions}-question quiz for: {topic} ({difficulty})")
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert quiz generator. You ONLY return valid JSON with no markdown formatting, no code blocks, and no explanations. Just pure JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=512 * num_questions,
        )
        
        response_text = chat_completion.choices[0].message.content.strip()
        print(f"📝 Got response from AI ({len(response_text)} chars)")
        
        # Clean response (remove markdown if present)
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        elif response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        response_text = response_text.strip()
        quiz_data = json.loads(response_text)
        
        if "quiz" not in quiz_data:
            raise ValueError("Missing 'quiz' key in response")
        if not isinstance(quiz_data["quiz"], list) or len(quiz_data["quiz"]) == 0:
            raise ValueError("Quiz must be a non-empty list")
        
        for i, q in enumerate(quiz_data["quiz"]):
            if "explanation" not in q:
                q["explanation"] = "No explanation provided."
            if not all(key in q for key in ["question", "options", "answer", "difficulty"]):
                raise ValueError(f"Question {i+1} missing required fields")
            if len(q["options"]) != 4:
                raise ValueError(f"Question {i+1} must have exactly 4 options")
            if q["answer"] not in q["options"]:
                raise ValueError(f"Question {i+1} answer must be one of the options")
        
        # Trim to requested count if AI returned more
        quiz_data["quiz"] = quiz_data["quiz"][:num_questions]
        
        print(f"✅ Generated {len(quiz_data['quiz'])} high-quality questions!")
        return quiz_data
        
    except json.JSONDecodeError as e:
        print(f"❌ JSON Parse Error: {e}")
        print("⚠️ Using intelligent fallback...")
        return generate_intelligent_fallback(topic, difficulty, num_questions)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("⚠️ Using intelligent fallback...")
        return generate_intelligent_fallback(topic, difficulty, num_questions)


def generate_quiz_from_text(text_content: str, difficulty: str, num_questions: int = 5):
    """Generate quiz specifically from provided text content"""
    
    safe_text = str(text_content)[:15000]
    
    prompt = f"""You are an expert quiz creator. Create a high-quality educational quiz based EXCLUSIVELY on the provided text below.
    
DIFFICULTY: {difficulty}

STRICT REQUIREMENTS:
1. Generate exactly {num_questions} multiple choice questions
2. Questions must be based ONLY on the provided text
3. All 4 options must be plausible
4. Only ONE option is correct
5. Provide a brief explanation for the correct answer

Return ONLY valid JSON in this EXACT format:
{{
    "quiz": [
        {{
            "question": "Question based on text?",
            "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
            "answer": "Option 1",
            "explanation": "Reference from text explaining why.",
            "difficulty": "{difficulty}"
        }}
    ]
}}

SOURCE TEXT:
{safe_text}

Generate the quiz now:"""

    try:
        print(f"📄 Generating {num_questions}-question quiz from PDF text ({len(safe_text)} chars)")
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert quiz generator. You ONLY return valid JSON. No markdown, no intro/outro."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.5,
            max_tokens=512 * num_questions,
        )
        
        response_text = chat_completion.choices[0].message.content.strip()
        
        if response_text.startswith("```json"): response_text = response_text[7:]
        elif response_text.startswith("```"): response_text = response_text[3:]
        if response_text.endswith("```"): response_text = response_text[:-3]
        
        result = json.loads(response_text.strip())
        if "quiz" in result:
            result["quiz"] = result["quiz"][:num_questions]
        return result

    except Exception as e:
        print(f"❌ PDF Generation Error: {e}")
        return {
            "error": "Failed to generate quiz from PDF. The text might be too complex or unclear.",
            "quiz": []
        }


def generate_intelligent_fallback(topic: str, difficulty: str, num_questions: int = 5):
    """Generate topic-specific intelligent fallback quiz"""
    
    topic_lower = topic.lower()
    
    if any(word in topic_lower for word in ['python', 'javascript', 'java', 'programming', 'code', 'c++', 'ruby', 'php', 'swift']):
        return programming_quiz(topic, difficulty, num_questions)
    elif any(word in topic_lower for word in ['machine learning', 'ai', 'data science', 'deep learning', 'neural', 'tensorflow', 'pytorch']):
        return data_science_quiz(topic, difficulty, num_questions)
    elif any(word in topic_lower for word in ['react', 'angular', 'vue', 'html', 'css', 'web', 'frontend', 'backend']):
        return web_dev_quiz(topic, difficulty, num_questions)
    elif any(word in topic_lower for word in ['cricket', 'football', 'soccer', 'tennis', 'basketball', 'sport']):
        return sports_quiz(topic, difficulty, num_questions)
    elif any(word in topic_lower for word in ['physics', 'chemistry', 'biology', 'science']):
        return science_quiz(topic, difficulty, num_questions)
    else:
        return generic_quality_quiz(topic, difficulty, num_questions)


def programming_quiz(topic: str, difficulty: str, num_questions: int = 5):
    quizzes = {
        "easy": [
            {"question": f"What is a variable in {topic}?", "options": ["A container that stores data values", "A type of loop statement", "A function that returns nothing", "A comment in the code"], "answer": "A container that stores data values", "explanation": "Variables are used to store information to be referenced and manipulated in a computer program.", "difficulty": difficulty},
            {"question": f"Which of these is a data type in {topic}?", "options": ["Integer", "Compiler", "Algorithm", "Syntax"], "answer": "Integer", "explanation": "Integer is a basic data type representing whole numbers.", "difficulty": difficulty},
            {"question": f"What does a function do in {topic}?", "options": ["Groups reusable code that performs a specific task", "Stores multiple variables", "Creates new programming languages", "Deletes old code"], "answer": "Groups reusable code that performs a specific task", "explanation": "Functions group related code into a reusable block.", "difficulty": difficulty},
            {"question": f"What is a loop used for in {topic}?", "options": ["Repeating a block of code multiple times", "Declaring variables", "Importing libraries", "Creating classes"], "answer": "Repeating a block of code multiple times", "explanation": "Loops execute a block of code repeatedly until a condition is met.", "difficulty": difficulty},
            {"question": f"Which symbol is commonly used for assignment in {topic}?", "options": ["=", "==", "->", "::"], "answer": "=", "explanation": "The = operator assigns a value to a variable.", "difficulty": difficulty}
        ],
        "medium": [
            {"question": f"What is the time complexity of binary search in {topic}?", "options": ["O(log n)", "O(n)", "O(n²)", "O(1)"], "answer": "O(log n)", "explanation": "Binary search halves the search space each step, giving O(log n) time.", "difficulty": difficulty},
            {"question": f"In {topic}, what is recursion?", "options": ["A function that calls itself", "A loop that runs forever", "A variable that changes type", "A method to import modules"], "answer": "A function that calls itself", "explanation": "Recursion occurs when a function calls itself to solve a smaller version of the problem.", "difficulty": difficulty},
            {"question": f"What is inheritance in {topic} OOP?", "options": ["A class acquiring properties from another class", "Copying code from one file to another", "Declaring multiple variables", "Deleting unused functions"], "answer": "A class acquiring properties from another class", "explanation": "Inheritance allows a child class to reuse attributes and methods of a parent class.", "difficulty": difficulty},
            {"question": f"Which data structure uses LIFO principle in {topic}?", "options": ["Stack", "Queue", "Array", "Linked List"], "answer": "Stack", "explanation": "A Stack follows Last-In-First-Out: the last element added is the first removed.", "difficulty": difficulty},
            {"question": f"What does API stand for in {topic}?", "options": ["Application Programming Interface", "Advanced Program Integration", "Automated Process Implementation", "Application Protocol Interface"], "answer": "Application Programming Interface", "explanation": "An API defines how software components should interact.", "difficulty": difficulty}
        ],
        "hard": [
            {"question": f"In {topic}, what is the space complexity of merge sort?", "options": ["O(n)", "O(log n)", "O(1)", "O(n²)"], "answer": "O(n)", "explanation": "Merge sort requires O(n) auxiliary space for the temporary arrays during merging.", "difficulty": difficulty},
            {"question": f"What is a decorator in {topic}?", "options": ["A function that modifies another function's behavior", "A variable that decorates code", "A comment style", "A type of loop"], "answer": "A function that modifies another function's behavior", "explanation": "Decorators wrap a function to extend its behavior without explicitly modifying it.", "difficulty": difficulty},
            {"question": f"What is the purpose of a hash table in {topic}?", "options": ["Fast data retrieval with O(1) average time complexity", "Sorting data in ascending order", "Storing data sequentially", "Creating backup copies"], "answer": "Fast data retrieval with O(1) average time complexity", "explanation": "Hash tables use a hash function to map keys to buckets for near-instant lookups.", "difficulty": difficulty},
            {"question": f"In {topic}, what is a closure?", "options": ["A function that has access to variables from an outer scope", "A loop that closes automatically", "A file that's been saved", "A class that cannot be inherited"], "answer": "A function that has access to variables from an outer scope", "explanation": "Closures capture variables from their enclosing scope even after that scope has exited.", "difficulty": difficulty},
            {"question": f"What is the CAP theorem in {topic} distributed systems?", "options": ["You can only guarantee 2 of: Consistency, Availability, Partition tolerance", "All three properties can be guaranteed simultaneously", "Consistency is always the priority", "Partitions should never be tolerated"], "answer": "You can only guarantee 2 of: Consistency, Availability, Partition tolerance", "explanation": "The CAP theorem states a distributed system can only satisfy two of three guarantees at once.", "difficulty": difficulty}
        ]
    }
    return {"quiz": quizzes.get(difficulty, quizzes["medium"])[:num_questions]}


def data_science_quiz(topic: str, difficulty: str, num_questions: int = 5):
    questions = [
        {"question": f"What is the main purpose of {topic}?", "options": ["Extracting insights and patterns from data", "Creating websites", "Designing graphics", "Managing databases only"], "answer": "Extracting insights and patterns from data", "explanation": "Data science focuses on analyzing data to find meaningful insights, trends, and patterns.", "difficulty": difficulty},
        {"question": f"Which algorithm is commonly used in {topic} for classification?", "options": ["Decision Trees", "Bubble Sort", "Linear Search", "Binary Search"], "answer": "Decision Trees", "explanation": "Decision Trees are a popular supervised learning method for classification and regression.", "difficulty": difficulty},
        {"question": f"What does overfitting mean in {topic}?", "options": ["Model performs well on training data but poorly on new data", "Model runs too fast", "Data is too large", "Algorithm is too simple"], "answer": "Model performs well on training data but poorly on new data", "explanation": "Overfitting happens when a model learns noise from training data, failing to generalize.", "difficulty": difficulty},
        {"question": f"In {topic}, what is cross-validation used for?", "options": ["Assessing model performance and preventing overfitting", "Creating new datasets", "Deleting outliers", "Formatting data"], "answer": "Assessing model performance and preventing overfitting", "explanation": "Cross-validation evaluates model performance on unseen data to prevent overfitting.", "difficulty": difficulty},
        {"question": f"What is a neural network in {topic}?", "options": ["A computational model inspired by biological neural networks", "A type of database", "A sorting algorithm", "A web framework"], "answer": "A computational model inspired by biological neural networks", "explanation": "Neural networks are inspired by brain structure and are used in deep learning.", "difficulty": difficulty}
    ]
    return {"quiz": questions[:num_questions]}


def web_dev_quiz(topic: str, difficulty: str, num_questions: int = 5):
    questions = [
        {"question": f"What does HTML stand for in {topic}?", "options": ["HyperText Markup Language", "High Tech Modern Language", "Hyper Transfer Mode Link", "Home Tool Markup Language"], "answer": "HyperText Markup Language", "explanation": "HTML is the standard markup language for creating web pages.", "difficulty": difficulty},
        {"question": f"In {topic}, what is CSS used for?", "options": ["Styling and layout of web pages", "Server-side logic", "Database management", "Network configuration"], "answer": "Styling and layout of web pages", "explanation": "CSS describes the presentation and layout of HTML documents.", "difficulty": difficulty},
        {"question": f"What is the DOM in {topic}?", "options": ["Document Object Model - programming interface for HTML", "Data Object Manager", "Digital Online Media", "Database Operation Method"], "answer": "Document Object Model - programming interface for HTML", "explanation": "The DOM represents an HTML document as a tree structure that scripts can manipulate.", "difficulty": difficulty},
        {"question": f"In {topic}, what is responsive design?", "options": ["Designing websites that adapt to different screen sizes", "Making websites load faster", "Creating animated elements", "Building server infrastructure"], "answer": "Designing websites that adapt to different screen sizes", "explanation": "Responsive design ensures a site renders well across devices and screen sizes.", "difficulty": difficulty},
        {"question": f"What is AJAX used for in {topic}?", "options": ["Updating web pages without reloading", "Styling text", "Creating databases", "Compiling code"], "answer": "Updating web pages without reloading", "explanation": "AJAX lets pages exchange data with a server and update content without a full page reload.", "difficulty": difficulty}
    ]
    return {"quiz": questions[:num_questions]}


def sports_quiz(topic: str, difficulty: str, num_questions: int = 5):
    questions = [
        {"question": f"How many players are on each team in {topic}?", "options": ["11 (cricket/football)", "5", "7", "9"], "answer": "11 (cricket/football)", "explanation": "Standard teams in cricket and football consist of 11 players.", "difficulty": difficulty},
        {"question": f"What is a key skill required in {topic}?", "options": ["Hand-eye coordination and teamwork", "Computer programming", "Mathematical calculations", "Public speaking"], "answer": "Hand-eye coordination and teamwork", "explanation": "Physical sports heavily rely on motor skills and effective teamwork.", "difficulty": difficulty},
        {"question": f"What is the main objective in {topic}?", "options": ["Score more points/runs than the opponent", "Complete tasks individually", "Solve puzzles", "Build structures"], "answer": "Score more points/runs than the opponent", "explanation": "The primary goal in competitive sports is to outscore the opponent.", "difficulty": difficulty},
        {"question": f"In {topic}, what does strategy involve?", "options": ["Planning plays and anticipating opponent moves", "Following a fixed script", "Random actions", "Individual performance only"], "answer": "Planning plays and anticipating opponent moves", "explanation": "Strategic thinking involves analyzing the game state and planning tactical moves.", "difficulty": difficulty},
        {"question": f"What is important for success in {topic}?", "options": ["Regular practice and physical fitness", "Luck alone", "Expensive equipment only", "Theoretical knowledge without practice"], "answer": "Regular practice and physical fitness", "explanation": "Consistent training and good physical condition are fundamental to success in sports.", "difficulty": difficulty}
    ]
    return {"quiz": questions[:num_questions]}


def science_quiz(topic: str, difficulty: str, num_questions: int = 5):
    questions = [
        {"question": f"What is the scientific method in {topic}?", "options": ["Observation, hypothesis, experiment, conclusion", "Guessing without testing", "Reading books only", "Following traditions"], "answer": "Observation, hypothesis, experiment, conclusion", "explanation": "The scientific method is a systematic process for exploring observations and answering questions.", "difficulty": difficulty},
        {"question": f"In {topic}, what is a controlled experiment?", "options": ["An experiment where variables are carefully controlled", "An experiment done in space", "An experiment without any planning", "An experiment using computers only"], "answer": "An experiment where variables are carefully controlled", "explanation": "Controlled experiments isolate variables to identify cause-and-effect relationships.", "difficulty": difficulty},
        {"question": f"What role does evidence play in {topic}?", "options": ["It supports or refutes hypotheses and theories", "It is ignored in favor of beliefs", "It is only used for decoration", "It has no importance"], "answer": "It supports or refutes hypotheses and theories", "explanation": "Empirical evidence is the foundation for validating or rejecting scientific claims.", "difficulty": difficulty},
        {"question": f"Why is peer review important in {topic}?", "options": ["It validates findings and ensures quality", "It slows down progress", "It is unnecessary", "It only benefits reviewers"], "answer": "It validates findings and ensures quality", "explanation": "Peer review allows experts to evaluate research for validity and significance.", "difficulty": difficulty},
        {"question": f"What is replication in {topic}?", "options": ["Repeating experiments to verify results", "Copying someone's homework", "Making clones", "Memorizing formulas"], "answer": "Repeating experiments to verify results", "explanation": "Replication confirms the reliability of experimental results by reproducing them.", "difficulty": difficulty}
    ]
    return {"quiz": questions[:num_questions]}


def generic_quality_quiz(topic: str, difficulty: str, num_questions: int = 5):
    questions = [
        {"question": f"What fundamental principles underpin {topic}?", "options": ["Systematic knowledge and evidence-based practices", "Random guesses and superstitions", "Personal opinions without verification", "Outdated traditions only"], "answer": "Systematic knowledge and evidence-based practices", "explanation": "Most fields rely on structured methodologies and evidence to build reliable knowledge.", "difficulty": difficulty},
        {"question": f"How has {topic} evolved over time?", "options": ["Through research, innovation, and accumulated knowledge", "It has remained completely unchanged", "Only through accidental discoveries", "By ignoring new information"], "answer": "Through research, innovation, and accumulated knowledge", "explanation": "Evolution in any field is driven by continuous research and building on past discoveries.", "difficulty": difficulty},
        {"question": f"What distinguishes experts in {topic} from novices?", "options": ["Deep understanding, experience, and continuous learning", "Just reading one article", "Natural talent alone", "Expensive equipment"], "answer": "Deep understanding, experience, and continuous learning", "explanation": "Expertise requires deep knowledge, practical experience, and ongoing learning.", "difficulty": difficulty},
        {"question": f"How does {topic} contribute to society?", "options": ["By solving problems and advancing human knowledge", "It has no real-world impact", "Only through entertainment", "By making things more complicated"], "answer": "By solving problems and advancing human knowledge", "explanation": "Fields of study aim to address challenges and improve quality of life.", "difficulty": difficulty},
        {"question": f"What approach is most effective when learning {topic}?", "options": ["Active practice combined with theoretical understanding", "Pure memorization without understanding", "Avoiding all challenges", "Learning only theory without practice"], "answer": "Active practice combined with theoretical understanding", "explanation": "Effective learning balances studying concepts with applying them in real scenarios.", "difficulty": difficulty}
    ]
    return {"quiz": questions[:num_questions]}