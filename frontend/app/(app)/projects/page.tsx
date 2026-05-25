"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getProjects, createProject } from "@/lib/api";
import { Project } from "@/lib/types";
import { Plus, FolderKanban } from "lucide-react";
import toast from "react-hot-toast";
import { formatDistanceToNow } from "date-fns";

export default function ProjectsPage() {
  const [name, setName] = useState("");
  const [desc, setDesc] = useState("");
  const [showForm, setShowForm] = useState(false);
  const qc = useQueryClient();

  const { data: projects, isLoading } = useQuery<Project[]>({
    queryKey: ["projects"],
    queryFn: () => getProjects().then((r) => r.data),
  });

  const createMut = useMutation({
    mutationFn: () => createProject({ name, description: desc || undefined }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["projects"] });
      setName(""); setDesc(""); setShowForm(false);
      toast.success("Project created");
    },
    onError: (e: any) => toast.error(e.response?.data?.detail ?? "Error"),
  });

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Projects</h1>
        <button
          onClick={() => setShowForm((v) => !v)}
          className="flex items-center gap-2 px-4 py-2 bg-brand-600 text-white rounded-lg text-sm hover:bg-brand-700"
        >
          <Plus size={16} /> New project
        </button>
      </div>

      {showForm && (
        <div className="bg-white border rounded-xl p-5 mb-6 space-y-3">
          <h2 className="font-semibold">New project</h2>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Project name"
            className="w-full border rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
          <textarea
            value={desc}
            onChange={(e) => setDesc(e.target.value)}
            placeholder="Description (optional)"
            className="w-full border rounded-md px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-brand-500"
            rows={2}
          />
          <div className="flex gap-2">
            <button
              onClick={() => createMut.mutate()}
              disabled={!name || createMut.isPending}
              className="px-4 py-2 bg-brand-600 text-white rounded-md text-sm hover:bg-brand-700 disabled:opacity-60"
            >
              Create
            </button>
            <button onClick={() => setShowForm(false)} className="px-4 py-2 border rounded-md text-sm hover:bg-gray-50">
              Cancel
            </button>
          </div>
        </div>
      )}

      {isLoading && <p className="text-sm text-gray-400">Loading…</p>}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {projects?.map((p) => (
          <div key={p.id} className="bg-white border rounded-xl p-5 hover:border-brand-500 transition-colors">
            <div className="flex items-start gap-3">
              <div className="p-2 bg-brand-50 rounded-lg mt-0.5">
                <FolderKanban size={18} className="text-brand-600" />
              </div>
              <div className="flex-1 min-w-0">
                <h3 className="font-semibold truncate">{p.name}</h3>
                <p className="text-xs text-gray-500 font-mono">{p.slug}</p>
                {p.description && <p className="text-sm text-gray-600 mt-1 line-clamp-2">{p.description}</p>}
                <div className="flex items-center justify-between mt-3 text-xs text-gray-400">
                  <span>{p.artifact_count} approved artifacts</span>
                  <span>{formatDistanceToNow(new Date(p.created_at), { addSuffix: true })}</span>
                </div>
                <p className="text-xs font-mono text-gray-300 mt-1 truncate">id: {p.id}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
