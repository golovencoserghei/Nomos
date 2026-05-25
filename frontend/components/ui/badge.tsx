import { clsx } from "clsx";

const variants = {
  pending: "bg-yellow-100 text-yellow-800",
  approved: "bg-green-100 text-green-800",
  rejected: "bg-red-100 text-red-800",
  archived: "bg-gray-100 text-gray-600",
  architecture: "bg-purple-100 text-purple-800",
  precedent: "bg-blue-100 text-blue-800",
  warning: "bg-orange-100 text-orange-800",
  onboarding: "bg-teal-100 text-teal-800",
  other: "bg-gray-100 text-gray-700",
};

export function Badge({ label, variant }: { label: string; variant?: keyof typeof variants }) {
  return (
    <span className={clsx("inline-flex items-center px-2 py-0.5 rounded text-xs font-medium", variants[variant ?? "other"])}>
      {label}
    </span>
  );
}
