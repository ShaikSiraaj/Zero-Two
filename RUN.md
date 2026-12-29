# Run Zero Two v0.2

1. Install Python 3.11+ and Ollama (https://ollama.com).
2. `ollama pull llama3.2:3b`
3. From this folder: `python -m app.main`
4. Voice dependencies: `pip install -r requirements-voice.txt`
5. Commands: `/models`, `/pull <model>`, `/voice`, `/speak`, `/reset`, `/exit`
6. Tests: `python -m unittest -v`

Core has no pip dependencies. Voice requires the packages in `requirements-voice.txt`.
