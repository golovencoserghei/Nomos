"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getArtifacts, reviewArtifact, upvoteArtifact } from "@/lib/api";
import { Artifact } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { ThumbsUp, CheckCircle, XCircle, ChevronDown, ChevronUp } from "lucide-react";
import toast from "react-hot-toast";
import { formatDistanceToNow } from "date-fns";

const STATUSES = ["all", "pending", "approved", "rejected", "archived"] as const;
const TYPES = ["all", "architecture", "precedent", "warning", "onboarding", "other"] as const;

function ArtifactCard({ artifact }: { artifact: Artifact }) {
  const [expanded, setExpanded] = useState(false);
  const [comment, setComment] = useState("");
  const qc = useQueryClient();

  const reviewMut = useMutation({
    mutationFn: ({ decision }: { decision: string }) => reviewArtifact(artifact.id, decision, comment || undefined),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["artifacts"] }); toast.success("Review submitted"); },
    onError: (e: any) => toast.error(e.response?.data?.detail ?? "Error"),
  });

  const upvoteMut = useMutation({
    mutationFn: () => upvoteArtifact(artifact.id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["artifacts"] }),
  });

  return (
    <div className="bg-white rounded-xl border hover:border-gray-300 transition-colors">
      <div className="p-5">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap mb-1">
              <Badge label={artifact.status} variant={artifact.status} />
              <Badge label={artifact.artifact_type} variant={artifact.artifact_type as any} />
              {artifact.tags.map((t) => (
                <span key={t} className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded">{t}</span>
              ))}
            </div>
            <h3 className="font-semibold text-base">{artifact.title}</h3>
            <p className="text-sm text-gray-500 mt-0.5">{artifact.summary}</p>
            <p className="text-xs text-gray-400 mt-1">
              by {artifact.author_username} · {formatDistanceToNow(new Date(artifact.created_at), { addSuffix: true })}
            </p>
          </div>
          <div className="flex items-center gap-3 text-sm text-gray-400 shrink-0">
            <button onClick={() => upvoteMut.mutate()} className="flex items-center gap-1 hover:text-brand-600">
              <ThumbsUp size={14} /> {artifact.metrics.usefulness_upvotes}
            </button>
            <span title="Times retrieved">🔍 {artifact.metrics.times_retrieved}</span>
            <button onClick={() => setExpanded((v) => !v)} className="hover:text-gray-700">
              {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
            </button>
          </div>
        </div>

        {expanded && (
          <div className="mt-4 space-y-4">
            <pre className="text-sm bg-gray-50 rounded-lg p-4 whitespace-pre-wrap border text-gray-800">{artifact.content}</pre>

            {artifact.status === "pending" && (
              <div className="space-y-2">
                <textarea
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                  placeholder="Optional review comment…"
                  className="w-full border rounded-md px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-brand-500"
                  rows={2}
                />
                <div className="flex gap-2">
                  <button
                    onClick={() => reviewMut.mutate({ decision: "approved" })}
                    className="flex items-center gap-1.5 px-3 py-1.5 bg-green-600 text-white rounded-md text-sm hover:bg-green-700"
                  >
                    <CheckCircle size={14} /> Approve
                  </button>
                  <button
                    onClick={() => reviewMut.mutate({ decision: "rejected" })}
                    className="flex items-center gap-1.5 px-3 py-1.5 bg-red-600 text-white rounded-md text-sm hover:bg-red-700"
                  >
                    <XCircle size={14} /> Reject
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default function ArtifactsPage() {
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [typeFilter, setTypeFilter] = useState<string>("all");

  const params: Record<string, string> = {};
  if (statusFilter !== "all") params.status = statusFilter;
  if (typeFilter !== "all") params.artifact_type = typeFilter;

  const { data: artifacts, isLoading } = useQuery<Artifact[]>({
    queryKey: ["artifacts", params],
    queryFn: () => getArtifacts(params).then((r) => r.data),
  });

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Artifacts</h1>

      <div className="flex gap-3 flex-wrap mb-6">
        <div className="flex gap-1 bg-white border rounded-lg p-1">
          {STATUSES.map((s) => (
            <button
              key={s}
              onClick={() => setStatusFilter(s)}
              className={`px-3 py-1 rounded text-sm capitalize ${statusFilter === s ? "bg-brand-600 text-white" : "text-gray-600 hover:bg-gray-100"}`}
            >
              {s}
            </button>
          ))}
        </div>
        <div className="flex gap-1 bg-white border rounded-lg p-1">
          {TYPES.map((t) => (
            <button
              key={t}
              onClick={() => setTypeFilter(t)}
              className={`px-3 py-1 rounded text-sm capitalize ${typeFilter === t ? "bg-brand-600 text-white" : "text-gray-600 hover:bg-gray-100"}`}
            >
              {t}
            </button>
          ))}
        </div>
      </div>

      {isLoading && <p className="text-sm text-gray-400">Loading…</p>}
      {artifacts?.length === 0 && !isLoading && <p className="text-sm text-gray-400">No artifacts found.</p>}

      <div className="space-y-3">
        {artifacts?.map((a) => <ArtifactCard key={a.id} artifact={a} />)}
      </div>
    </div>
  );
}
