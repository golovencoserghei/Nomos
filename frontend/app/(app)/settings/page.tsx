"use client";

import { useQuery } from "@tanstack/react-query";
import { getMe, getUsers } from "@/lib/api";
import { User } from "@/lib/types";
import { formatDistanceToNow } from "date-fns";

export default function SettingsPage() {
  const { data: me } = useQuery<User>({ queryKey: ["me"], queryFn: () => getMe().then((r) => r.data) });
  const { data: users } = useQuery<User[]>({ queryKey: ["users"], queryFn: () => getUsers().then((r) => r.data) });

  return (
    <div className="max-w-2xl space-y-8">
      <div>
        <h1 className="text-2xl font-bold mb-4">Settings</h1>

        <div className="bg-white border rounded-xl p-5">
          <h2 className="font-semibold mb-3">Your account</h2>
          {me && (
            <dl className="grid grid-cols-2 gap-2 text-sm">
              <dt className="text-gray-500">Username</dt>
              <dd className="font-medium">{me.username}</dd>
              <dt className="text-gray-500">Email</dt>
              <dd>{me.email}</dd>
              <dt className="text-gray-500">Role</dt>
              <dd>{me.is_admin ? "Admin" : "Member"}</dd>
            </dl>
          )}
        </div>
      </div>

      <div className="bg-white border rounded-xl p-5">
        <h2 className="font-semibold mb-3">MCP connection</h2>
        <p className="text-sm text-gray-500 mb-3">
          Use these details to configure the MCP client on your machine.
        </p>
        <dl className="space-y-2 text-sm font-mono">
          <div className="flex items-center gap-3 bg-gray-50 rounded-lg px-3 py-2">
            <span className="text-gray-400 font-sans">API URL</span>
            <span>{process.env.NEXT_PUBLIC_API_URL}/api/v1</span>
          </div>
          <div className="flex items-center gap-3 bg-gray-50 rounded-lg px-3 py-2">
            <span className="text-gray-400 font-sans">User ID</span>
            <span className="break-all">{me?.id ?? "—"}</span>
          </div>
        </dl>
      </div>

      <div className="bg-white border rounded-xl p-5">
        <h2 className="font-semibold mb-3">Team members</h2>
        {users?.length === 0 && <p className="text-sm text-gray-400">No users yet.</p>}
        <ul className="divide-y">
          {users?.map((u) => (
            <li key={u.id} className="py-2 flex items-center justify-between text-sm">
              <div>
                <span className="font-medium">{u.username}</span>
                <span className="text-gray-400 ml-2">{u.email}</span>
              </div>
              <div className="flex items-center gap-2 text-xs text-gray-400">
                {u.is_admin && <span className="bg-brand-100 text-brand-700 px-2 py-0.5 rounded font-medium">admin</span>}
                <span>joined {formatDistanceToNow(new Date(u.created_at), { addSuffix: true })}</span>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
