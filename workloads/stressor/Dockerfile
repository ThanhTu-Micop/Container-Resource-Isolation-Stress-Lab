FROM python:3.12-slim

WORKDIR /app
COPY cpu.py memory.py ./

CMD ["sh", "-c", "if [ \"$STRESS_MODE\" = 'memory' ]; then python -u memory.py; elif [ \"$STRESS_MODE\" = 'both' ]; then python -u memory.py & python -u cpu.py; wait; else python -u cpu.py; fi"]
