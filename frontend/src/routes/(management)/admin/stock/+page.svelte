<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, apiFetch, formatDateTime } from '$lib/api';

	let products: any[] = [];
	let lowStockThreshold = 5;
	let lastChanges: Record<string, string> = {};
	let selectedProduct: any = null;
	let history: any[] = [];
	let newStock = 0;
	let reason = '';
	let errorMsg = '';
	let successMsg = '';
	let loading = true;

	async function loadStockList() {
		loading = true;
		try {
			const res = await apiFetch('/api/admin/stock');
			products = res.products;
			lowStockThreshold = res.low_stock_threshold;
			lastChanges = res.last_changes || {};
		} finally {
			loading = false;
		}
	}

	onMount(loadStockList);

	async function selectProduct(productId: number) {
		errorMsg = '';
		successMsg = '';
		const res = await apiFetch(`/api/admin/stock/${productId}`);
		selectedProduct = res.product;
		history = res.history;
		newStock = res.product.stock;
		reason = '';
	}

	async function saveAdjustment() {
		if (!selectedProduct) return;
		errorMsg = '';
		successMsg = '';
		try {
			const res = await apiFetch(`/api/admin/stock/${selectedProduct.product_id}`, {
				method: 'PUT',
				body: JSON.stringify({ new_stock: Number(newStock), reason: reason.trim() || 'Restock' })
			});
			selectedProduct = res.product;
			history = res.history;
			successMsg = 'Stock updated.';
			await loadStockList();
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to adjust stock.';
		}
	}
</script>

<div class="space-y-6">
	<h1 class="text-2xl font-bold text-stone-900">Stock Management</h1>

	<div class="card overflow-x-auto">
		{#if loading}
			<div class="p-6 text-sm text-stone-500">Loading stock...</div>
		{:else}
			<table class="w-full text-left text-sm">
				<thead class="border-b border-stone-200 bg-stone-50 text-xs uppercase text-stone-500">
					<tr>
						<th class="px-4 py-3">Product</th>
						<th class="px-4 py-3">Physical</th>
						<th class="px-4 py-3">Reserved</th>
						<th class="px-4 py-3">Available</th>
						<th class="px-4 py-3">Status</th>
						<th class="px-4 py-3">Last Change</th>
						<th class="px-4 py-3 text-right">Action</th>
					</tr>
				</thead>
				<tbody class="divide-y divide-stone-200">
					{#each products as p}
						<tr>
							<td class="px-4 py-3 font-medium text-stone-900">{p.name}</td>
							<td class="px-4 py-3">{p.stock}</td>
							<td class="px-4 py-3">{p.reserved_quantity}</td>
							<td class="px-4 py-3 font-semibold">{p.available_stock}</td>
							<td class="px-4 py-3">
								{#if p.available_stock === 0}
									<span class="rounded-full bg-red-50 px-2.5 py-0.5 text-xs font-medium text-red-700">Out of stock</span>
								{:else if p.available_stock < lowStockThreshold}
									<span class="rounded-full bg-amber-50 px-2.5 py-0.5 text-xs font-medium text-amber-700">Low stock</span>
								{:else}
									<span class="rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-medium text-emerald-700">In stock</span>
								{/if}
							</td>
							<td class="px-4 py-3 text-xs text-stone-500">{formatDateTime(lastChanges[String(p.product_id)])}</td>
							<td class="px-4 py-3 text-right">
								<button type="button" on:click={() => selectProduct(p.product_id)} class="font-medium text-brand-600 hover:underline">
									Adjust
								</button>
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		{/if}
	</div>

	{#if selectedProduct}
		<div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
			<form on:submit|preventDefault={saveAdjustment} class="card space-y-4 p-6">
				<h2 class="text-lg font-bold text-stone-900">Adjust Stock: {selectedProduct.name}</h2>
				<div class="grid grid-cols-3 gap-3 rounded-lg bg-stone-50 p-3 text-sm">
					<div><p class="text-xs text-stone-500">Current Stock</p><p class="font-bold">{selectedProduct.stock}</p></div>
					<div><p class="text-xs text-stone-500">Reserved</p><p class="font-bold">{selectedProduct.reserved_quantity}</p></div>
					<div><p class="text-xs text-stone-500">Available</p><p class="font-bold">{selectedProduct.available_stock}</p></div>
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="ns">New Physical Stock *</label>
					<input id="ns" type="number" min={selectedProduct.reserved_quantity} bind:value={newStock} required class="input-field mt-1" />
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="rs">Reason</label>
					<input id="rs" bind:value={reason} placeholder="Restock / Correction" class="input-field mt-1" />
				</div>
				{#if errorMsg}<div class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{errorMsg}</div>{/if}
				{#if successMsg}<div class="rounded-lg bg-emerald-50 px-3 py-2 text-sm text-emerald-700">{successMsg}</div>{/if}
				<button type="submit" class="btn-primary">Save Adjustment</button>
			</form>

			<div class="card p-6 space-y-3">
				<h2 class="text-lg font-bold text-stone-900">Stock History</h2>
				<table class="w-full text-left text-xs">
					<thead class="border-b border-stone-200 text-stone-500">
						<tr><th class="py-2">Date</th><th class="py-2">Change</th><th class="py-2">After</th><th class="py-2">Reason</th></tr>
					</thead>
					<tbody class="divide-y divide-stone-100">
						{#each history as h}
							<tr>
								<td class="py-2 text-stone-500">{formatDateTime(h.created_at)}</td>
								<td class="py-2 font-bold {h.change >= 0 ? 'text-emerald-700' : 'text-red-600'}">{h.change >= 0 ? `+${h.change}` : h.change}</td>
								<td class="py-2">{h.stock_after}</td>
								<td class="py-2 text-stone-700">{h.reason}</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		</div>
	{/if}
</div>
