import { writable } from 'svelte/store';
import { apiFetch } from '$lib/api';

export interface UserInfo {
	user_id: number;
	full_name: string;
	email: string;
	phone: string | null;
	role: 'customer' | 'owner';
	shipping_details?: {
		full_name: string;
		phone: string;
		email: string;
		address_line: string;
		ward: string;
		province: string;
	};
}

export interface PublicShopInfo {
	shop_name: string;
	shop_address: string;
	shop_phone: string;
	shop_email: string;
	enabled_payment_methods: string[];
	shipping_fee: number;
	privacy_policy: string;
	return_policy: string;
}

export const currentUser = writable<UserInfo | null>(null);
export const shopInfo = writable<PublicShopInfo | null>(null);
export const cartCount = writable<number>(0);

export async function refreshSession() {
	try {
		const res = await apiFetch<{ user: UserInfo | null }>('/api/auth/me');
		currentUser.set(res.user);
	} catch {
		currentUser.set(null);
	}
}

export async function refreshShopInfo() {
	try {
		const info = await apiFetch<PublicShopInfo>('/api/catalog/shop-info');
		shopInfo.set(info);
	} catch {
		// ignore initial load error
	}
}

export async function refreshCartCount() {
	try {
		const res = await apiFetch<{ cart: { item_count: number } }>('/api/cart');
		cartCount.set(res.cart.item_count);
	} catch {
		cartCount.set(0);
	}
}
