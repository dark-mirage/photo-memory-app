// Matches QuestionOut from backend api_schemas.py
export interface Question {
  id: number;
  text: string;
}

// Matches AnswerIn from backend api_schemas.py
export interface Answer {
  question_id: number;
  text: string;
}

// Matches UploadResponse from backend api_schemas.py
export interface UploadResponse {
  session_id: string;
  questions: Question[];
}

// Matches QuestionsResponse from backend api_schemas.py
export interface QuestionsResponse {
  session_id: string;
  questions: Question[];
}

// Matches StoryRequest from backend api_schemas.py
export interface StoryRequest {
  answers: Answer[];
}

// SSE event payloads from POST /story/{session_id}
export type SSEEventType = "chunk" | "done" | "error";

export interface SSEEvent {
  type: SSEEventType;
  content: string;
}

// App-level step tracking for the stepper UI
export type AppStep = "upload" | "questions" | "story";
