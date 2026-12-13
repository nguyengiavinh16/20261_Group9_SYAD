<script lang="ts">
	import { ApiError, apiFetch, formatDateTime, formatSelectedOptions, formatVnd } from '$lib/api';
	import OrderStatusBar from '$lib/components/OrderStatusBar.svelte';

	let orderCode = '';
	let email = '';
	let order: any = null;
	let errorMsg = '';
	let loading = false;

	async function handleTrack() {
		errorMsg = '';
		order = null;
		loading = true;
		try {
			const params = new URLSearchParams({ order_code: orderCode.trim(), email: email.trim() });
			const res = await apiFetch(`/api/orders/track?${params.toString()}`);
			order = res.order;
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Order not found';
		} finally {
			loading = false;
		}
	}
</script>

<div class="mx-auto max-w-3xl space-y-6">
	<h1 class="text-2xl font-bold text-stone-900">Track Order</h1>

	<form on:submit|preventDefault={handleTrack} class="card grid grid-cols-1 gap-4 p-5 sm:grid-cols-3 sm:items-end">
		<div>
			<label class="block text-sm font-medium text-stone-700" for="tcode">Order Code *</label>
			<input id="tcode" bind:value={orderCode} required placeholder="HM-261213-XXXX" class="input-field mt-1" />
		</div>
		<div>
			<label class="block text-sm font-medium text-stone-700" for="temail">Email *</label>
			<input id="temail" type="email" bind:value={email} required placeholder="you@example.com" class="input-field mt-1" />
		</div>
		<button type="submit" disabled={loading} class="btn-primary py-2">
			{loading ? 'Searching...' : 'Track Order'}
		</button>
	</form>

	{#if errorMsg}
		<div class="card p-6 text-center text-sm font-medium text-red-600">{errorMsg}</div>
	{/if}

	{#if order}
		<div class="card space-y-5 p-6">
			<div class="flex flex-wrap items-center justify-between gap-2">
				<div>
					<h2 class="text-lg font-bold text-stone-900">Order {order.order_code}</h2>
					<p class="text-xs text-stone-500">Placed on {formatDateTime(order.created_at)}</p>
				</div>
				<span class="text-base font-bold text-brand-700">{formatVnd(order.total)}</span>
			</div>

			<OrderStatusBar currentStatus={order.status} />

			{#if order.rejection_reason}
				<div class="rounded-lg bg-red-50 p-3 text-sm text-red-700">
					<strong>Rejection reason:</strong> {order.rejection_reason}
				</div>
			{/if}

			<div class="grid grid-cols-1 gap-4 rounded-lg bg-stone-50 p-4 text-sm sm:grid-cols-3">
				<div>
					<p class="text-xs text-stone-500">Payment</p>
					<p class="font-medium text-stone-900">{order.payment?.method} — {order.payment?.status}</p>
				</div>
				<div>
					<p class="text-xs text-stone-500">Carrier / Tracking</p>
					<p class="font-medium text-stone-900">
						{order.shipment ? `${order.shipment.carrier} — ${order.shipment.tracking_code}` : '—'}
					</p>
				</div>
				<div>
					<p class="text-xs text-stone-500">Estimated Lead Time</p>
					<p class="font-medium text-stone-900">{order.lead_time_days} day(s)</p>
				</div>
			</div>

			<div class="divide-y divide-stone-200 text-sm">
				{#each order.items as item}
					<div class="py-3 flex justify-between gap-4">
						<div>
							<p class="font-medium text-stone-900">{item.product_name} × {item.quantity}</p>
							{#if item.selected_options.length > 0}
								<p class="text-xs text-stone-500">{formatSelectedOptions(item.selected_options)}</p>
							{/if}
						</div>
						<span class="font-semibold">{formatVnd(item.subtotal)}</span>
					</div>
				{/each}
			</div>
		</div>
	{/if}
</div>
