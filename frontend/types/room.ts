export type RoomStatus = "vacant" | "occupied" | "cleaning" | "inspected" | "out_of_order";

export interface Room {
  id: number;
  room_number: string;
  floor: number;
  room_type: "single" | "double" | "suite";
  status: RoomStatus;
  priority_score: number;
  checkout_time: string | null;
  is_stay: boolean;
  is_vip: boolean;
  assigned_to: string | null;
  notes: string | null;
  updated_at: string;
}

export interface UpdateRoomPayload {
  status?: RoomStatus;
  assigned_to?: string;
  notes?: string;
}
