
import os, sys
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool

if not os.getenv("GROQ_API_KEY"):
    raise SystemExit("Ajoutez la variable d'environnement GROQ_API_KEY")

llm = LLM(model=os.getenv("MODEL", "groq/openai/gpt-oss-20b"))

fichier = sys.argv[1] if len(sys.argv) > 1 else "cours.txt"


# --- Tool : l-agent kay9ra bih l-cours ---
@tool("lire_cours")
def lire_cours(query: str = "") -> str:
    """Retourne le contenu du cours de l'etudiant.

    query: Parametre optionnel, non utilise.
    """
    with open(fichier, encoding="utf-8") as f:
        return f.read()[:6000]


# --- Agents ---
professeur = Agent(
    role="Professeur",
    goal="Resumer le cours simplement",
    backstory="Tu expliques aux etudiants avec des mots simples.",
    tools=[lire_cours],
    llm=llm,
    verbose=True,
)

examinateur = Agent(
    role="Examinateur",
    goal="Verifier que l'etudiant a compris",
    backstory="Tu poses des questions claires et justes.",
    llm=llm,
    verbose=True,
)

# --- Tasks ---
resume = Task(
    description="Lis le cours avec l'outil lire_cours, puis resume-le en francais.",
    expected_output="5 points courts.",
    agent=professeur,
)

quiz = Task(
    description="A partir du resume, cree un quiz.",
    expected_output="3 questions QCM avec les reponses a la fin.",
    agent=examinateur,
    context=[resume],
    output_file="quiz.md",
)

# --- Crew ---
crew = Crew(
    agents=[professeur, examinateur],
    tasks=[resume, quiz],
    process=Process.sequential,
    max_rpm=10,  # limite les requetes (compte gratuit)
    verbose=True,
)

if __name__ == "__main__":
    if not os.path.exists(fichier):
        sys.exit(f"Fichier introuvable : {fichier}")
    print(crew.kickoff())

