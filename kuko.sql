
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS question (
    id_question INTEGER PRIMARY KEY,
    Question TEXT,
    Answers TEXT,
    K INTEGER
);

CREATE TABLE IF NOT EXISTS qset (
    id_set INTEGER PRIMARY KEY,
    id_question INTEGER 
);

CREATE TABLE IF NOT EXISTS quiz (
    id_quiz INTEGER PRIMARY KEY,
    id_set INTEGER,
    State TEXT,
    Points INTEGER,
    timestamp_p TEXT,
    timestamp_e TEXT,
    question_i INTEGER DEFAULT 0,
    Participants TEXT,
    FOREIGN KEY (id_set) REFERENCES qset(id_set) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS results (
    id_result INTEGER PRIMARY KEY,
    id_quiz INTEGER,
    question_i INTEGER DEFAULT 0,
    Participants TEXT,
    Answer TEXT,
    FOREIGN KEY (id_quiz) REFERENCES quiz(id_quiz) ON DELETE CASCADE
);


