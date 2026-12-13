<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { apiFetch } from '$lib/api';
	import {
		cartCount,
		currentUser,
		refreshCartCount,
		refreshSession,
		refreshShopInfo,
		shopInfo
	} from '$lib/stores/session';

	let policyModalTitle = '';
	let policyModalText = '';

	onMount(async () => {
		await Promise.all([refreshSession(), refreshShopInfo(), refreshCartCount()]);
	});

	async function handleLogout() {
		await apiFetch('/api/auth/logout', { method: 'POST' });
		currentUser.set(null);
		await refreshCartCount();
		await goto('/');
	}

	function openPolicy(kind: 'privacy' | 'return') {
		if (!$shopInfo) return;
		if (kind === 'privacy') {
			policyModalTitle = 'Privacy Policy (Decree 13/2023/ND-CP)';
			policyModalText = $shopInfo.privacy_policy;
		} else {
			policyModalTitle = 'Return & Refund Policy';
			policyModalText = $shopInfo.return_policy;
		}
	}
</script>

<div class="flex min-h-screen flex-col">
	<header class="sticky top-0 z-30 border-b border-stone-200 bg-white/95 backdrop-blur">
		<div class="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3.5">
			<a href="/" class="flex items-center gap-2.5 text-lg font-bold tracking-tight text-brand-900">
				<span class="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-sm text-white">MN</span>
				<span>{$shopInfo?.shop_name ?? 'Mộc Nhiên Handmade'}</span>
			</a>

			<nav class="flex flex-wrap items-center gap-4 text-sm font-medium text-stone-700">
				<a href="/" class="hover:text-brand-600">Products</a>
				<a href="/track-order" class="hover:text-brand-600">Track Order</a>
				<a href="/cart" class="rounded-full bg-brand-50 px-3 py-1 text-brand-700 hover:bg-brand-100">
					Cart ({$cartCount})
				</a>
				{#if $currentUser?.role === 'customer'}
					<a href="/my-orders" class="hover:text-brand-600">My Orders</a>
					<button on:click={handleLogout} class="text-stone-500 hover:text-red-600">Log Out</button>
				{:else}
					<a href="/login" class="hover:text-brand-600">Log In</a>
					<a href="/register" class="btn-primary !py-1.5 !px-3">Register</a>
				{/if}
			</nav>
		</div>
	</header>

	<main class="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:py-8">
		<slot />
	</main>

	<footer class="border-t border-stone-200 bg-white">
		<div class="mx-auto flex max-w-6xl flex-col justify-between gap-4 px-4 py-6 text-xs text-stone-500 sm:flex-row sm:items-center">
			<div>
				<p class="font-semibold text-stone-700">{$shopInfo?.shop_name ?? 'Mộc Nhiên Handmade'}</p>
				<p>{$shopInfo?.shop_address ?? ''} • {$shopInfo?.shop_phone ?? ''} • {$shopInfo?.shop_email ?? ''}</p>
			</div>
			<div class="flex flex-wrap items-center gap-4">
				<button type="button" on:click={() => openPolicy('privacy')} class="underline hover:text-brand-600">
					Privacy Policy
				</button>
				<button type="button" on:click={() => openPolicy('return')} class="underline hover:text-brand-600">
					Return Policy
				</button>
				<a href="/admin/login" class="text-stone-400 hover:text-stone-600">Shop Management</a>
			</div>
		</div>
	</footer>
</div>

{#if policyModalTitle}
	<div class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
		<div class="card max-w-lg w-full p-6">
			<h3 class="text-lg font-bold text-stone-900">{policyModalTitle}</h3>
			<p class="mt-3 whitespace-pre-line text-sm leading-relaxed text-stone-600">{policyModalText}</p>
			<div class="mt-5 flex justify-end">
				<button type="button" on:click={() => (policyModalTitle = '')} class="btn-primary">Close</button>
			</div>
		</div>
	</div>
{/if}
