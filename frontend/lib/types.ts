export interface User {
  id: string;
  email: string;
  username: string;
  is_active: boolean;
  is_admin: boolean;
  created_at: string;
}

export interface Project {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  created_at: string;
  artifact_count: number;
}

export interface ArtifactMetrics {
  times_retrieved: number;
  usefulness_upvotes: number;
  last_retrieved_at: string | null;
}

export interface Artifact {
  id: string;
  schema_version: string;
  project_id: string;
  author_id: string | null;
  author_username: string | null;
  title: string;
  summary: string;
  content: string;
  artifact_type: string;
  tags: string[];
  status: "pending" | "approved" | "rejected" | "archived";
  metrics: ArtifactMetrics;
  metadata_: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface ArtifactReview {
  id: string;
  artifact_id: string;
  reviewer_id: string | null;
  reviewer_username: string | null;
  decision: "approved" | "rejected";
  comment: string | null;
  created_at: string;
}

export interface SearchResult {
  artifact_id: string;
  title: string;
  summary: string;
  content: string;
  artifact_type: string;
  tags: string[];
  score: number;
}
