<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	import { apiFetch } from '$lib/api';
	import { currentUser, refreshSession, refreshShopInfo, shopInfo } from '$lib/stores/session';

	let checking = true;

	onMount(async () => {
		await Promise.all([refreshSession(), refreshShopInfo()]);
		if (!$currentUser || $currentUser.role !== 'owner') {
			await goto('/admin/login');
			return;
		}
		checking = false;
	});

	async function handleLogout() {
		await apiFetch('/api/auth/logout', { method: 'POST' });
		currentUser.set(null);
		await goto('/admin/login');
	}

	const mainNav = [
		{ label: 'Dashboard', href: '/admin/dashboard' },
		{ label: 'Products', href: '/admin/products' },
		{ label: 'Stock', href: '/admin/stock' },
		{ label: 'Orders', href: '/admin/orders' },
		{ label: 'Reviews', href: '/admin/reviews' }
	];

	const adminNav = [
		{ label: 'Notifications', href: '/admin/settings/notifications' },
		{ label: 'Shop Settings', href: '/admin/settings/shop' },
		{ label: 'Owner Account', href: '/admin/account' }
	];

	$: currentPath = $page.url.pathname;
</script>

{#if checking}
	<div class="flex min-h-screen items-center justify-center text-sm text-stone-500">
		Verifying management session...
	</div>
{:else}
	<div class="flex min-h-screen flex-col bg-stone-50">
		<header class="border-b border-stone-200 bg-white">
			<div class="flex items-center justify-between px-6 py-3.5">
				<div class="flex items-center gap-3">
					<span class="font-bold text-brand-900">{$shopInfo?.shop_name ?? 'Moc Nhien Handmade'} — Management</span>
				</div>
				<div class="flex items-center gap-4 text-sm">
					<a href="/" target="_blank" class="text-stone-500 hover:text-brand-600">View Storefront</a>
					<button type="button" on:click={handleLogout} class="font-medium text-red-600 hover:underline">
						Log Out
					</button>
				</div>
			</div>
		</header>

		<div class="flex flex-1 flex-col md:flex-row">
			<aside class="w-full border-b border-stone-200 bg-white p-4 md:w-60 md:border-b-0 md:border-r">
				<nav class="space-y-1">
					{#each mainNav as item}
						<a
							href={item.href}
							class="block rounded-lg px-3 py-2 text-sm font-medium transition {currentPath.startsWith(item.href)
								? 'bg-brand-50 text-brand-700 font-semibold'
								: 'text-stone-700 hover:bg-stone-100'}"
						>
							{item.label}
						</a>
					{/each}

					<div class="my-3 border-t border-stone-200 pt-3">
						<p class="px-3 pb-1.5 text-[11px] font-bold uppercase tracking-wider text-stone-400">
							Administration
						</p>
						{#each adminNav as item}
							<a
								href={item.href}
								class="block rounded-lg px-3 py-2 text-sm font-medium transition {currentPath.startsWith(item.href)
									? 'bg-brand-50 text-brand-700 font-semibold'
									: 'text-stone-700 hover:bg-stone-100'}"
							>
								{item.label}
							</a>
						{/each}
					</div>
				</nav>
			</aside>

			<main class="flex-1 p-5 sm:p-8">
				<slot />
			</main>
		</div>
	</div>
{/if}
