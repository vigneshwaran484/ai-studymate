"""Placeholder content for the UI. The backend will replace all of this."""

SAMPLE_ANSWER = {
    "text": "Photosynthesis takes place in the chloroplasts, which contain chlorophyll.",
    "page_number": 2,
    "passage": "Chloroplasts contain chlorophyll and are the site of photosynthesis.",
}

SAMPLE_SUMMARY = {
    "overview": "These notes introduce plant cells, photosynthesis and respiration.",
    "key_points": [
        "Plant cells have a cell wall, chloroplasts and a large vacuole.",
        "Photosynthesis uses light, water and carbon dioxide to make glucose.",
        "Respiration releases energy from glucose in the mitochondria.",
    ],
}

SAMPLE_QUIZ = [
    {
        "topic": "Cell structure",
        "question": "Which part of a plant cell contains chlorophyll?",
        "options": ["Nucleus", "Chloroplast", "Vacuole", "Cell wall"],
        "answer": "Chloroplast",
        "explanation": "Chlorophyll is held inside the chloroplasts.",
        "page_number": 1,
    },
    {
        "topic": "Photosynthesis",
        "question": "Which gas do plants take in for photosynthesis?",
        "options": ["Oxygen", "Nitrogen", "Carbon dioxide", "Hydrogen"],
        "answer": "Carbon dioxide",
        "explanation": "Carbon dioxide and water are used to make glucose.",
        "page_number": 2,
    },
    {
        "topic": "Respiration",
        "question": "Where does aerobic respiration mainly take place?",
        "options": ["Mitochondria", "Ribosomes", "Chloroplast", "Cell wall"],
        "answer": "Mitochondria",
        "explanation": "Most of the energy is released in the mitochondria.",
        "page_number": 3,
    },
]

# Marks earned in each topic, as the dashboard would load them from SQLite.
SAMPLE_PROGRESS = {
    "Cell structure": {"correct": 9, "total": 10},
    "Photosynthesis": {"correct": 7, "total": 10},
    "Respiration": {"correct": 4, "total": 10},
}
