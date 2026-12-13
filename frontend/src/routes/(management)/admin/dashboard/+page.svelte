<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, apiFetch, formatVnd } from '$lib/api';

	const today = new Date();
	const prior = new Date(today);
	prior.setDate(today.getDate() - 30);

	let dateFrom = prior.toISOString().slice(0, 10);
	let dateTo = today.toISOString().slice(0, 10);
	let report: any = null;
	let errorMsg = '';
	let loading = true;

	async function loadReport() {
		errorMsg = '';
		if (dateFrom > dateTo) {
			errorMsg = 'Start date cannot be after end date.';
			return;
		}
		loading = true;
		try {
			const params = new URLSearchParams({ date_from: dateFrom, date_to: dateTo });
			report = await apiFetch(`/api/admin/reports/sales?${params.toString()}`);
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to load sales report.';
		} finally {
			loading = false;
		}
	}

	onMount(loadReport);
</script>

<div class="space-y-6">
	<div class="flex flex-wrap items-end justify-between gap-4">
		<h1 class="text-2xl font-bold text-stone-900">Dashboard — Sales Report</h1>
		<form on:submit|preventDefault={loadReport} class="flex flex-wrap items-end gap-2">
			<div>
				<label class="block text-xs text-stone-500" for="df">From</label>
				<input id="df" type="date" bind:value={dateFrom} class="input-field !py-1.5" />
			</div>
			<div>
				<label class="block text-xs text-stone-500" for="dt">To</label>
				<input id="dt" type="date" bind:value={dateTo} class="input-field !py-1.5" />
			</div>
			<button type="submit" class="btn-primary">Apply Range</button>
		</form>
	</div>

	{#if errorMsg}
		<div class="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{errorMsg}</div>
	{/if}

	{#if loading && !report}
		<div class="py-12 text-center text-sm text-stone-500">Loading report...</div>
	{:else if report}
		<div class="grid grid-cols-1 gap-4 sm:grid-cols-3">
			<div class="card p-5">
				<p class="text-xs font-medium uppercase text-stone-500">Valid Orders</p>
				<p class="mt-2 text-3xl font-bold text-stone-900">{report.order_count}</p>
			</div>
			<div class="card p-5">
				<p class="text-xs font-medium uppercase text-stone-500">Completed Revenue</p>
				<p class="mt-2 text-3xl font-bold text-brand-700">{formatVnd(report.revenue)}</p>
			</div>
			<div class="card p-5">
				<p class="text-xs font-medium uppercase text-stone-500">Pending Confirmation</p>
				<p class="mt-2 text-3xl font-bold text-amber-600">{report.pending_count}</p>
			</div>
		</div>

		<div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
			<div class="card p-5">
				<h2 class="text-base font-bold text-stone-900">Best-Selling Products</h2>
				{#if report.best_sellers.length === 0}
					<p class="mt-3 text-sm text-stone-500">No completed orders in this period.</p>
				{:else}
					<table class="mt-3 w-full text-left text-sm">
						<thead class="border-b border-stone-200 text-xs text-stone-500">
							<tr><th class="py-2">Product</th><th class="py-2 text-right">Units Sold</th></tr>
						</thead>
						<tbody class="divide-y divide-stone-100">
							{#each report.best_sellers as item}
								<tr>
									<td class="py-2 font-medium text-stone-800">{item.product_name}</td>
									<td class="py-2 text-right font-semibold">{item.quantity}</td>
								</tr>
							{/each}
						</tbody>
					</table>
				{/if}
			</div>

			<div class="card p-5">
				<div class="flex items-center justify-between">
					<h2 class="text-base font-bold text-stone-900">Low-Stock Alerts</h2>
					<a href="/admin/stock" class="text-xs font-medium text-brand-600 hover:underline">Manage Stock →</a>
				</div>
				{#if report.low_stock_products.length === 0}
					<p class="mt-3 text-sm text-stone-500">All products are above the low-stock threshold.</p>
				{:else}
					<table class="mt-3 w-full text-left text-sm">
						<thead class="border-b border-stone-200 text-xs text-stone-500">
							<tr><th class="py-2">Product</th><th class="py-2 text-right">Available</th></tr>
						</thead>
						<tbody class="divide-y divide-stone-100">
							{#each report.low_stock_products as p}
								<tr>
									<td class="py-2 font-medium text-stone-800">{p.name}</td>
									<td class="py-2 text-right font-semibold {p.available_stock === 0 ? 'text-red-600' : 'text-amber-600'}">
										{p.available_stock}
									</td>
								</tr>
							{/each}
						</tbody>
					</table>
				{/if}
			</div>
		</div>
	{/if}
</div>
