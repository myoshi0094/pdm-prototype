import type { Room, UpdateRoomPayload } from "@/types/room";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function fetchJSON<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(res.status, body.detail ?? res.statusText);
  }
  return res.json();
}

export const roomsApi = {
  getTopRooms: (n = 3) => fetchJSON<Room[]>(`${API_BASE}/api/rooms/top?n=${n}`),

  getAllRooms: (params?: { floor?: number; status?: string }) => {
    const qs = new URLSearchParams(
      Object.entries(params ?? {}).filter(([, v]) => v != null) as string[][]
    );
    return fetchJSON<Room[]>(`${API_BASE}/api/rooms?${qs}`);
  },

  updateRoom: (id: number, payload: UpdateRoomPayload) =>
    fetchJSON<Room>(`${API_BASE}/api/rooms/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
};
