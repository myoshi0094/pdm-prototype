"use client";
import { useCallback, useEffect, useState } from "react";
import ChatPanel from "@/components/ChatPanel";
import RoomCard from "@/components/RoomCard";
import { roomsApi } from "@/lib/api";
import type { Room } from "@/types/room";

export default function Dashboard() {
  const [topRooms, setTopRooms] = useState<Room[]>([]);
  const [allRooms, setAllRooms] = useState<Room[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<"top" | "all" | "chat">("top");

  const fetchRooms = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [top, all] = await Promise.all([roomsApi.getTopRooms(3), roomsApi.getAllRooms()]);
      setTopRooms(top);
      setAllRooms(all);
    } catch (e) {
      setError(e instanceof Error ? e.message : "データの取得に失敗しました");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchRooms();
  }, [fetchRooms]);

  return (
    <main className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm sticky top-0 z-10">
        <div className="max-w-2xl mx-auto px-4 py-4 flex items-center justify-between">
          <h1 className="text-2xl font-bold text-gray-900">Jtas</h1>
          <button
            type="button"
            onClick={fetchRooms}
            className="text-sm text-blue-600 font-semibold px-4 py-2 rounded-lg border border-blue-200"
          >
            更新
          </button>
        </div>
        <div className="max-w-2xl mx-auto px-4 flex gap-1 pb-3">
          <button
            type="button"
            onClick={() => setTab("top")}
            className={`flex-1 py-2 rounded-lg text-sm font-semibold transition ${
              tab === "top" ? "bg-blue-500 text-white" : "bg-gray-100 text-gray-600"
            }`}
          >
            優先TOP3
          </button>
          <button
            type="button"
            onClick={() => setTab("all")}
            className={`flex-1 py-2 rounded-lg text-sm font-semibold transition ${
              tab === "all" ? "bg-blue-500 text-white" : "bg-gray-100 text-gray-600"
            }`}
          >
            全部屋一覧
          </button>
          {/* AIチャットタブ（一時非表示）
          <button
            type="button"
            onClick={() => setTab("chat")}
            className={`flex-1 py-2 rounded-lg text-sm font-semibold transition ${
              tab === "chat" ? "bg-blue-500 text-white" : "bg-gray-100 text-gray-600"
            }`}
          >
            AIチャット
          </button>
          */}
        </div>
      </header>

      <div className="max-w-2xl mx-auto px-4 py-6">
        {loading && <div className="text-center py-12 text-gray-400 text-lg">読み込み中...</div>}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-red-700 mb-4">
            {error}
          </div>
        )}
        {!loading && !error && tab === "top" && (
          <div className="space-y-4">
            <p className="text-gray-500 text-sm">今すぐ清掃が必要な部屋</p>
            {topRooms.length === 0 ? (
              <p className="text-center py-12 text-gray-400">清掃が必要な部屋はありません</p>
            ) : (
              topRooms.map((room, i) => (
                <RoomCard key={room.id} room={room} rank={i + 1} onUpdated={fetchRooms} />
              ))
            )}
          </div>
        )}
        {!loading && !error && tab === "all" && (
          <div className="space-y-4">
            <p className="text-gray-500 text-sm">全 {allRooms.length} 部屋（優先度順）</p>
            {allRooms.map((room) => (
              <RoomCard key={room.id} room={room} onUpdated={fetchRooms} />
            ))}
          </div>
        )}
        {tab === "chat" && <ChatPanel />}
      </div>
    </main>
  );
}
