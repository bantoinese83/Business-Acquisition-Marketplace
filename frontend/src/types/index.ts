export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: "admin" | "seller" | "buyer" | "moderator";
  phone?: string;
  bio?: string;
  avatar?: string;
  is_verified: boolean;
  qualification_status?: "pending" | "approved" | "rejected";
  rating: number;
  total_transactions: number;
  created_at: string;
  updated_at: string;
}

export interface BusinessListing {
  id: number;
  owner: number;
  owner_email: string;
  owner_name: string;
  name: string;
  description: string;
  industry: string;
  location: string;
  city: string;
  state?: string;
  country: string;
  asking_price: string;
  annual_revenue?: string;
  annual_profit?: string;
  ebitda?: string;
  employees?: number;
  established_year?: number;
  website?: string;
  status: "draft" | "published" | "pending_review" | "sold" | "withdrawn";
  visibility: "public" | "private";
  views_count: number;
  inquiries_count: number;
  images: ListingImage[];
  created_at: string;
  updated_at: string;
  published_at?: string;
}

export interface ListingImage {
  id: number;
  image: string;
  caption?: string;
  is_primary: boolean;
  order: number;
}

export interface Transaction {
  id: number;
  listing: number;
  listing_name: string;
  buyer: number;
  buyer_email: string;
  seller: number;
  seller_email: string;
  status: string;
  agreed_price?: string;
  escrow_id?: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
}

export interface Conversation {
  id: number;
  listing?: number;
  listing_name?: string;
  participants: number[];
  participants_data: Array<{
    id: number;
    email: string;
    name: string;
  }>;
  last_message?: Message;
  unread_count: number;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: number;
  conversation: number;
  sender: number;
  sender_email: string;
  sender_name: string;
  content: string;
  is_read: boolean;
  read_at?: string;
  attachments: MessageAttachment[];
  created_at: string;
}

export interface MessageAttachment {
  id: number;
  file: string;
  filename: string;
  file_size: number;
  uploaded_at: string;
}

export interface Notification {
  id: number;
  notification_type: string;
  title: string;
  message: string;
  is_read: boolean;
  read_at?: string;
  action_url?: string;
  metadata: Record<string, any>;
  created_at: string;
}
