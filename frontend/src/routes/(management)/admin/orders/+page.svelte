<script lang="ts">
	import { onMount } from 'svelte';
	import { apiFetch, formatDateTime, formatVnd } from '$lib/api';

	let orders: any[] = [];
	let statusFilter = '';
	let paymentStatusFilter = '';
	let dateFilter = '';
	let loading = true;

	async function loadOrders() {
		loading = true;
		try {
			const params = new URLSearchParams();
			if (statusFilter) params.set('status', statusFilter);
			if (paymentStatusFilter) params.set('payment_status', paymentStatusFilter);
			if (dateFilter) {
				params.set('date_from', dateFilter);
				params.set('date_to', dateFilter);
			}
			const res = await apiFetch(`/api/admin/orders?${params.toString()}`);
			orders = res.orders;
		} finally {
			loading = false;
		}
	}

	onMount(loadOrders);
</script>

<div class="space-y-6">
	<h1 class="text-2xl font-bold text-stone-900">Order List</h1>

	<form on:submit|preventDefault={loadOrders} class="card grid grid-cols-1 gap-3 p-4 sm:grid-cols-4 sm:items-end">
		<div>
			<label class="block text-xs text-stone-500" for="os">Order Status</label>
			<select id="os" bind:value={statusFilter} class="input-field mt-1">
				<option value="">All</option>
				{#each ['Pending Confirmation', 'Confirmed', 'In Preparation', 'Shipped', 'Completed', 'Rejected', 'Cancelled'] as s}
					<option value={s}>{s}</option>
				{/each}
			</select>
		</div>
		<div>
			<label class="block text-xs text-stone-500" for="ps">Payment Status</label>
			<select id="ps" bind:value={paymentStatusFilter} class="input-field mt-1">
				<option value="">All</option>
				{#each ['Awaiting Payment', 'Pay on Delivery', 'Paid', 'Cancelled'] as ps}
					<option value={ps}>{ps}</option>
				{/each}
			</select>
		</div>
		<div>
			<label class="block text-xs text-stone-500" for="od">Order Date</label>
			<input id="od" type="date" bind:value={dateFilter} class="input-field mt-1" />
		</div>
		<button type="submit" class="btn-primary">Filter</button>
	</form>

	<div class="card overflow-x-auto">
		{#if loading}
			<div class="p-8 text-center text-sm text-stone-500">Loading orders...</div>
		{:else if orders.length === 0}
			<div class="p-8 text-center text-sm text-stone-500">No suitable order found.</div>
		{:else}
			<table class="w-full text-left text-sm">
				<thead class="border-b border-stone-200 bg-stone-50 text-xs uppercase text-stone-500">
					<tr>
						<th class="px-4 py-3">Order Code</th>
						<th class="px-4 py-3">Date</th>
						<th class="px-4 py-3">Customer</th>
						<th class="px-4 py-3">Total</th>
						<th class="px-4 py-3">Order Status</th>
						<th class="px-4 py-3">Payment</th>
						<th class="px-4 py-3 text-right">Details</th>
					</tr>
				</thead>
				<tbody class="divide-y divide-stone-200">
					{#each orders as o}
						<tr>
							<td class="px-4 py-3 font-semibold text-stone-900">{o.order_code}</td>
							<td class="px-4 py-3 text-xs text-stone-500">{formatDateTime(o.created_at)}</td>
							<td class="px-4 py-3">{o.recipient_name}</td>
							<td class="px-4 py-3 font-medium">{formatVnd(o.total)}</td>
							<td class="px-4 py-3"><span class="rounded-full bg-stone-100 px-2.5 py-0.5 text-xs font-medium">{o.status}</span></td>
							<td class="px-4 py-3 text-xs text-stone-600">{o.payment_method} ({o.payment_status})</td>
							<td class="px-4 py-3 text-right">
								<a href="/admin/orders/{o.order_id}" class="font-medium text-brand-600 hover:underline">Open</a>
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		{/if}
	</div>
</div>
