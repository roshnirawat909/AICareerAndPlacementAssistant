# AI-Powered Career & Placement Assistant

A professional Streamlit-based major project to support students with career guidance, resume analysis, skill gap assessment, roadmap planning, mock interviews, DSA practice, and AI-powered guidance.

## Features

- Guest access
- Registration and login system
- Profile management
- Resume analyzer with PDF support
- Career recommendation engine
- Skill gap analysis
- Personalized roadmap generation
- Mock interview system
- DSA practice module
- AI career assistant
- Job matching dashboard
- Progress tracking

## Tech Stack

- Python
- Streamlit
- SQLite
- SQLAlchemy
- Groq API
- Pandas
- NumPy
- Scikit-learn
- Plotly
- PyPDF2
- Passlib + bcrypt
- Pillow

## Project Structure

```text
career-placement-assistant/
├── app.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
├── database/
├── auth/
├── ai/
├── ml/
├── pages/
├── components/
├── utils/
├── assets/
├── data/
└── logs/
```

## Local Setup on Windows

1. Create a folder

   ```powershell
   mkdir career-placement-assistant
   cd career-placement-assistant
   ```

2. Create a virtual environment

   ```powershell
   python -m venv venv
   ```

3. Activate the venv

   ```powershell
   venv\Scripts\activate
   ```

4. Install dependencies

   ```powershell
   pip install -r requirements.txt
   ```

5. Configure environment variables
   Create a `.env` file with:

   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

6. Run the application
   ```powershell
   streamlit run app.py
   ```

## Deploy to Streamlit Community Cloud

1. Push the project to a GitHub repository and create an app from `app.py` in Streamlit Community Cloud.
2. In the app settings, add the Groq key under **Secrets**:

   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   ```

   Keep `.env`, database files, resume PDFs, and profile photos out of the repository. The repository can remain private while the app is publicly accessible.
3. The app currently uses SQLite and local file storage. Data written on Streamlit Community Cloud may not persist across restarts or redeployments; use managed storage before relying on it for durable user data.

## Database

The application uses SQLite with SQLAlchemy ORM and creates the database automatically when the app starts.

## Future Improvements

- Add cloud deployment
- Add more job categories
- Add more detailed interview scoring
- Add resume comparison across multiple versions
- Add real-time placement analytics

## Authors

Project developed for academic demonstration and major project submission.
