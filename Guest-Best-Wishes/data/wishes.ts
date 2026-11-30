import wishesJson from "./wishes.json";

export interface GuestWish {
  id: string;
  name: string;
  message: string;
}

// Guest records imported from the submitted Excel workbook.
// Replace this array with an API/database response when a backend is added.
export const guestWishes: GuestWish[] = wishesJson;
