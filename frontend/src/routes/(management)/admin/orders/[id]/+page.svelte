<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch, formatDateTime, formatSelectedOptions, formatVnd } from '$lib/api';
	import OrderStatusBar from '$lib/components/OrderStatusBar.svelte';

	let order: any = null;
	let allowedActions: string[] = [];
	let rejectReason = '';
	let showRejectInput = false;
	let errorMsg = '';
	let loading = true;

	$: orderId = Number($page.params.id);

	async function loadOrder() {
		loading = true;
		try {
			const res = await apiFetch(`/api/admin/orders/${orderId}`);
			order = res.order;
			allowedActions = res.allowed_actions || [];
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to load order.';
		} finally {
			loading = false;
		}
	}

	onMount(loadOrder);

	async function runAction(action: string) {
		errorMsg = '';
		if (action === 'ship') {
			await goto(`/admin/orders/${orderId}/ship`);
			return;
		}
		if (action === 'reject') {
			if (!showRejectInput) {
				showRejectInput = true;
				return;
			}
			if (rejectReason.trim().length < 2) {
				errorMsg = 'Please enter a rejection reason.';
				return;
			}
		}

		const endpoints: Record<string, { url: string; body?: any }> = {
			confirm: { url: `/api/admin/orders/${orderId}/confirm` },
			reject: { url: `/api/admin/orders/${orderId}/reject`, body: { reason: rejectReason.trim() } },
			mark_paid: { url: `/api/admin/orders/${orderId}/mark-paid` },
			cancel: { url: `/api/admin/orders/${orderId}/cancel-unpaid` },
			start_preparation: { url: `/api/admin/orders/${orderId}/start-preparation` },
			complete: { url: `/api/admin/orders/${orderId}/complete` }
		};
		const target = endpoints[action];
		if (!target) return;

		try {
			const res = await apiFetch(target.url, {
				method: 'POST',
				body: target.body ? JSON.stringify(target.body) : undefined
			});
			order = res.order;
			allowedActions = res.allowed_actions || [];
			showRejectInput = false;
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Action failed.';
		}
	}
</script>

<div class="space-y-6">
	<div class="flex items-center justify-between">
		<h1 class="text-2xl font-bold text-stone-900">Order Details</h1>
		<a href="/admin/orders" class="btn-secondary">← Back to Order List</a>
	</div>

	{#if loading}
		<div class="py-12 text-center text-sm text-stone-500">Loading...</div>
	{:else if !order}
		<div class="card p-6 text-red-600">{errorMsg}</div>
	{:else}
		<div class="card space-y-6 p-6">
			<div class="flex flex-wrap items-center justify-between gap-2">
				<div>
					<h2 class="text-xl font-bold text-stone-900">{order.order_code}</h2>
					<p class="text-xs text-stone-500">Placed at {formatDateTime(order.created_at)}</p>
				</div>
				<span class="text-xl font-bold text-brand-700">{formatVnd(order.total)}</span>
			</div>

			<OrderStatusBar currentStatus={order.status} />

			<div class="grid grid-cols-1 gap-4 md:grid-cols-2">
				<div class="rounded-lg bg-stone-50 p-4 text-sm space-y-1">
					<h3 class="font-bold text-stone-800">Customer & Shipping</h3>
					<p>{order.recipient_name} — {order.phone}</p>
					<p class="text-stone-600">{order.email}</p>
					<p class="text-stone-600">{order.shipping_address}</p>
				</div>
				<div class="rounded-lg bg-stone-50 p-4 text-sm space-y-1">
					<h3 class="font-bold text-stone-800">Payment & Shipment</h3>
					<p>Method: <strong>{order.payment?.method}</strong></p>
					<p>Payment Status: <strong>{order.payment?.status}</strong></p>
					{#if order.payment?.transfer_reference}
						<p>Transfer Ref: <strong>{order.payment.transfer_reference}</strong></p>
					{/if}
					<p>Shipment: {order.shipment ? `${order.shipment.carrier} — ${order.shipment.tracking_code}` : 'Not shipped'}</p>
				</div>
			</div>

			<div class="overflow-x-auto">
				<table class="w-full text-left text-sm">
					<thead class="border-b border-stone-200 text-xs uppercase text-stone-500">
						<tr>
							<th class="py-2">Item</th>
							<th class="py-2">Unit Price</th>
							<th class="py-2">Qty</th>
							<th class="py-2 text-right">Subtotal</th>
						</tr>
					</thead>
					<tbody class="divide-y divide-stone-100">
						{#each order.items as item}
							<tr>
								<td class="py-3">
									<p class="font-medium text-stone-900">{item.product_name}</p>
									{#if item.selected_options.length > 0}
										<p class="text-xs text-stone-500">{formatSelectedOptions(item.selected_options)}</p>
									{/if}
								</td>
								<td class="py-3">{formatVnd(item.unit_price)}</td>
								<td class="py-3">{item.quantity}</td>
								<td class="py-3 text-right font-semibold">{formatVnd(item.subtotal)}</td>
							</tr>
						{/each}
					</tbody>
				</table>
				<div class="mt-3 border-t border-stone-200 pt-3 text-right text-sm space-y-1">
					<p class="text-stone-600">Items Subtotal: {formatVnd(order.items_total)}</p>
					<p class="text-stone-600">Shipping Fee: {formatVnd(order.shipping_fee)}</p>
					<p class="text-base font-bold text-stone-900">Grand Total: {formatVnd(order.total)}</p>
				</div>
			</div>

			{#if errorMsg}
				<div class="rounded-lg bg-red-50 px-4 py-2.5 text-sm text-red-700">{errorMsg}</div>
			{/if}

			{#if showRejectInput}
				<div class="space-y-2 rounded-lg border border-red-200 bg-red-50 p-4">
					<label class="block text-sm font-medium text-red-900" for="rr">Rejection Reason *</label>
					<input id="rr" bind:value={rejectReason} class="input-field" placeholder="Explain why this order is rejected" />
					<div class="flex gap-2">
						<button type="button" on:click={() => runAction('reject')} class="btn-danger">Submit Rejection</button>
						<button type="button" on:click={() => (showRejectInput = false)} class="btn-secondary">Cancel</button>
					</div>
				</div>
			{/if}

			<div class="flex flex-wrap gap-2 pt-2">
				{#if allowedActions.includes('confirm')}
					<button type="button" on:click={() => runAction('confirm')} class="btn-primary">Confirm Order</button>
				{/if}
				{#if allowedActions.includes('reject')}
					<button type="button" on:click={() => runAction('reject')} class="btn-danger">Reject Order</button>
				{/if}
				{#if allowedActions.includes('mark_paid')}
					<button type="button" on:click={() => runAction('mark_paid')} class="btn-secondary">Mark as Paid</button>
				{/if}
				{#if allowedActions.includes('cancel')}
					<button type="button" on:click={() => runAction('cancel')} class="btn-danger">Cancel Unpaid Order</button>
				{/if}
				{#if allowedActions.includes('start_preparation')}
					<button type="button" on:click={() => runAction('start_preparation')} class="btn-primary">Start Preparation</button>
				{/if}
				{#if allowedActions.includes('ship')}
					<button type="button" on:click={() => runAction('ship')} class="btn-primary">Ship Order</button>
				{/if}
				{#if allowedActions.includes('complete')}
					<button type="button" on:click={() => runAction('complete')} class="btn-primary">Mark as Completed</button>
				{/if}
			</div>
		</div>
	{/if}
</div>
