"use client";
import { useState } from "react";
import { roomsApi } from "@/lib/api";
import type { Room, RoomStatus } from "@/types/room";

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

interface Props {
  room: Room;
  rank?: number;
  onUpdated: () => void;
}

export default function RoomCard({ room, rank, onUpdated }: Props) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleStartCleaning = async () => {
    setLoading(true);
    setError(null);
    try {
      await roomsApi.updateRoom(room.id, { status: "cleaning" });
      onUpdated();
    } catch (e) {
      setError(e instanceof Error ? e.message : "エラーが発生しました");
    } finally {
      setLoading(false);
    }
  };

  const handleComplete = async () => {
    setLoading(true);
    setError(null);
    try {
      await roomsApi.updateRoom(room.id, { status: "inspected" });
      onUpdated();
    } catch (e) {
      setError(e instanceof Error ? e.message : "エラーが発生しました");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className={`
      rounded-2xl p-6 shadow-md border-2
      ${rank === 1 ? "border-red-400 bg-red-50" : "border-gray-200 bg-white"}
    `}
    >
      {rank && <span className="text-4xl font-black text-red-500">#{rank}</span>}

      <div className="flex items-center gap-3 mt-2">
        <h2 className="text-5xl font-bold">{room.room_number}</h2>
        {room.is_vip && (
          <span className="bg-amber-400 text-white text-sm font-bold px-3 py-1 rounded-full">
            VIP
          </span>
        )}
      </div>

      <span
        className={`
        inline-block mt-3 px-4 py-1 rounded-full text-base font-semibold
        ${STATUS_COLOR[room.status]}
      `}
      >
        {STATUS_LABEL[room.status]}
      </span>

      <div className="mt-4 space-y-1 text-gray-600 text-lg">
        {room.checkout_time && (
          <p>
            🕐 CO:{" "}
            {new Date(room.checkout_time).toLocaleTimeString("ja-JP", {
              hour: "2-digit",
              minute: "2-digit",
            })}
          </p>
        )}
        <p>{room.is_stay ? "🔄 連泊" : "🚪 アウト"}</p>
        <p className="font-semibold text-gray-800">優先スコア: {room.priority_score.toFixed(0)}</p>
      </div>

      {error && <p className="mt-3 text-red-600 text-sm">{error}</p>}

      <div className="mt-5 flex gap-3">
        {room.status === "vacant" && (
          <button
            type="button"
            onClick={handleStartCleaning}
            disabled={loading}
            className="flex-1 py-4 text-xl font-bold text-white bg-blue-500
                       rounded-xl active:scale-95 transition disabled:opacity-50"
          >
            {loading ? "..." : "清掃開始"}
          </button>
        )}
        {room.status === "cleaning" && (
          <button
            type="button"
            onClick={handleComplete}
            disabled={loading}
            className="flex-1 py-4 text-xl font-bold text-white bg-green-500
                       rounded-xl active:scale-95 transition disabled:opacity-50"
          >
            {loading ? "..." : "完了"}
          </button>
        )}
      </div>
    </div>
  );
}
