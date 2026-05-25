"use client";

import { useQuery } from "@tanstack/react-query";
import { getProjects, getArtifacts } from "@/lib/api";
import { Project, Artifact } from "@/lib/types";
import { FileText, FolderKanban, Clock, CheckCircle } from "lucide-react";

function StatCard({ label, value, icon: Icon, color }: { label: string; value: number; icon: React.ElementType; color: string }) {
  return (
    <div className="bg-white rounded-xl border p-5 flex items-center gap-4">
      <div className={`p-3 rounded-lg ${color}`}>
        <Icon size={20} className="text-white" />
      </div>
      <div>
        <p className="text-2xl font-bold">{value}</p>
        <p className="text-sm text-gray-500">{label}</p>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { data: projects } = useQuery<Project[]>({ queryKey: ["projects"], queryFn: () => getProjects().then((r) => r.data) });
  const { data: allArtifacts } = useQuery<Artifact[]>({ queryKey: ["artifacts-all"], queryFn: () => getArtifacts().then((r) => r.data) });

  const pending = allArtifacts?.filter((a) => a.status === "pending").length ?? 0;
  const approved = allArtifacts?.filter((a) => a.status === "approved").length ?? 0;

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Dashboard</h1>
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="Projects" value={projects?.length ?? 0} icon={FolderKanban} color="bg-brand-600" />
        <StatCard label="Total artifacts" value={allArtifacts?.length ?? 0} icon={FileText} color="bg-gray-600" />
        <StatCard label="Pending review" value={pending} icon={Clock} color="bg-yellow-500" />
        <StatCard label="Approved" value={approved} icon={CheckCircle} color="bg-green-500" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border p-5">
          <h2 className="font-semibold mb-4">Projects</h2>
          {projects?.length === 0 && <p className="text-sm text-gray-400">No projects yet.</p>}
          <ul className="space-y-2">
            {projects?.map((p) => (
              <li key={p.id} className="flex items-center justify-between text-sm">
                <span className="font-medium">{p.name}</span>
                <span className="text-gray-400">{p.artifact_count} artifacts</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="bg-white rounded-xl border p-5">
          <h2 className="font-semibold mb-4">Pending reviews</h2>
          {pending === 0 && <p className="text-sm text-gray-400">All caught up.</p>}
          <ul className="space-y-2">
            {allArtifacts?.filter((a) => a.status === "pending").slice(0, 8).map((a) => (
              <li key={a.id} className="text-sm">
                <span className="font-medium">{a.title}</span>
                <span className="ml-2 text-gray-400 text-xs">by {a.author_username}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
