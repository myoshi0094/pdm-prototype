import type { RoomStatus } from "@/types/room";

const STATUS_LABEL: Record<RoomStatus, string> = {
  vacant: "空室",
  occupied: "在室",
  cleaning: "清掃中",
  inspected: "点検済",
  out_of_order: "使用不可",
};

const STATUS_COLOR: Record<RoomStatus, string> = {
  vacant: "bg-green-100 text-green-800",
  occupied: "bg-yellow-100 text-yellow-800",
  cleaning: "bg-blue-100 text-blue-800",
  inspected: "bg-gray-100 text-gray-800",
  out_of_order: "bg-red-100 text-red-800",
};

export default function StatusBadge({ status }: { status: RoomStatus }) {
  return (
    <span className={`px-3 py-1 rounded-full text-sm font-semibold ${STATUS_COLOR[status]}`}>
      {STATUS_LABEL[status]}
    </span>
  );
}
