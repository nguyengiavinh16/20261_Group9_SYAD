<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch, formatDate, formatSelectedOptions, formatVnd } from '$lib/api';
	import OrderStatusBar from '$lib/components/OrderStatusBar.svelte';

	let orders: any[] = [];
	let selectedOrder: any = null;
	let reviewActions: Record<string, string> = {};
	let loading = true;
	let errorMsg = '';

	onMount(async () => {
		try {
			const res = await apiFetch('/api/my-orders');
			orders = res.orders;
		} catch (e: any) {
			if (e instanceof ApiError && e.status === 401) {
				await goto('/login');
				return;
			}
			errorMsg = e instanceof ApiError ? e.message : 'Unable to load orders.';
		} finally {
			loading = false;
		}
	});

	async function viewOrder(orderId: number) {
		const res = await apiFetch(`/api/my-orders/${orderId}`);
		selectedOrder = res.order;
		reviewActions = res.review_actions || {};
	}
</script>

<div class="space-y-6">
	<h1 class="text-2xl font-bold text-stone-900">My Orders</h1>

	{#if loading}
		<div class="py-12 text-center text-sm text-stone-500">Loading order history...</div>
	{:else if errorMsg}
		<div class="card p-6 text-red-600">{errorMsg}</div>
	{:else if orders.length === 0}
		<div class="card p-10 text-center">
			<p class="text-stone-600">No orders yet.</p>
			<a href="/" class="btn-primary mt-4">Browse Products</a>
		</div>
	{:else}
		<div class="card overflow-x-auto">
			<table class="w-full text-left text-sm">
				<thead class="border-b border-stone-200 bg-stone-50 text-xs uppercase text-stone-500">
					<tr>
						<th class="px-4 py-3">Order Code</th>
						<th class="px-4 py-3">Date</th>
						<th class="px-4 py-3">Total</th>
						<th class="px-4 py-3">Status</th>
						<th class="px-4 py-3 text-right">Action</th>
					</tr>
				</thead>
				<tbody class="divide-y divide-stone-200">
					{#each orders as o}
						<tr>
							<td class="px-4 py-3 font-semibold text-stone-900">{o.order_code}</td>
							<td class="px-4 py-3 text-stone-600">{formatDate(o.created_at)}</td>
							<td class="px-4 py-3 font-medium">{formatVnd(o.total)}</td>
							<td class="px-4 py-3"><span class="rounded-full bg-stone-100 px-2.5 py-0.5 text-xs font-medium">{o.status}</span></td>
							<td class="px-4 py-3 text-right">
								<button type="button" on:click={() => viewOrder(o.order_id)} class="font-medium text-brand-600 hover:underline">
									View
								</button>
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>

		{#if selectedOrder}
			<div class="card space-y-5 p-6">
				<div class="flex flex-wrap items-center justify-between gap-2">
					<h2 class="text-lg font-bold text-stone-900">Order {selectedOrder.order_code} Details</h2>
					<span class="font-bold text-brand-700">{formatVnd(selectedOrder.total)}</span>
				</div>

				<OrderStatusBar currentStatus={selectedOrder.status} />

				<div class="grid grid-cols-1 gap-4 rounded-lg bg-stone-50 p-4 text-sm sm:grid-cols-2">
					<div>
						<p class="text-xs text-stone-500">Payment</p>
						<p class="font-medium">{selectedOrder.payment?.method} — {selectedOrder.payment?.status}</p>
					</div>
					<div>
						<p class="text-xs text-stone-500">Carrier / Tracking</p>
						<p class="font-medium">{selectedOrder.shipment ? `${selectedOrder.shipment.carrier} (${selectedOrder.shipment.tracking_code})` : 'Not shipped yet'}</p>
					</div>
				</div>

				<div class="divide-y divide-stone-200 text-sm">
					{#each selectedOrder.items as item}
						<div class="py-3 flex flex-wrap items-center justify-between gap-3">
							<div>
								<p class="font-medium text-stone-900">{item.product_name} × {item.quantity}</p>
								{#if item.selected_options.length > 0}
									<p class="text-xs text-stone-500">{formatSelectedOptions(item.selected_options)}</p>
								{/if}
							</div>
							<div class="flex items-center gap-4">
								<span class="font-semibold">{formatVnd(item.subtotal)}</span>
								{#if reviewActions[String(item.order_item_id)]}
									<a href="/reviews/write/{item.order_item_id}" class="btn-secondary !py-1 !px-3 !text-xs">
										{reviewActions[String(item.order_item_id)] === 'edit' ? 'Edit Review' : 'Write a Review'}
									</a>
								{/if}
							</div>
						</div>
					{/each}
				</div>
			</div>
		{/if}
	{/if}
</div>
