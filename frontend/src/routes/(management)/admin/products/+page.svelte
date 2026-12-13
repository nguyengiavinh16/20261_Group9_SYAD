<script lang="ts">
	import { onMount } from 'svelte';
	import { apiFetch, formatVnd } from '$lib/api';

	let products: any[] = [];
	let pendingDeleteId: number | null = null;
	let message = '';
	let loading = true;

	async function loadProducts() {
		loading = true;
		try {
			const res = await apiFetch('/api/admin/products');
			products = res.products;
		} finally {
			loading = false;
		}
	}

	onMount(loadProducts);

	async function toggleVisibility(product: any) {
		await apiFetch(`/api/admin/products/${product.product_id}/visibility`, {
			method: 'PATCH',
			body: JSON.stringify({ is_published: !product.is_published })
		});
		await loadProducts();
	}

	async function confirmDelete() {
		if (pendingDeleteId === null) return;
		const res = await apiFetch(`/api/admin/products/${pendingDeleteId}`, { method: 'DELETE' });
		message =
			res.outcome === 'hidden'
				? 'Product has existing orders, so it was hidden instead of deleted to preserve order history.'
				: 'Product deleted permanently.';
		pendingDeleteId = null;
		await loadProducts();
	}
</script>

<div class="space-y-6">
	<div class="flex flex-wrap items-center justify-between gap-4">
		<h1 class="text-2xl font-bold text-stone-900">Product Management</h1>
		<a href="/admin/products/new" class="btn-primary">+ Add Product</a>
	</div>

	{#if message}
		<div class="rounded-lg bg-emerald-50 px-4 py-3 text-sm text-emerald-800">{message}</div>
	{/if}

	<div class="card overflow-x-auto">
		{#if loading}
			<div class="p-8 text-center text-sm text-stone-500">Loading products...</div>
		{:else}
			<table class="w-full text-left text-sm">
				<thead class="border-b border-stone-200 bg-stone-50 text-xs uppercase text-stone-500">
					<tr>
						<th class="px-4 py-3">Product</th>
						<th class="px-4 py-3">Category</th>
						<th class="px-4 py-3">Price</th>
						<th class="px-4 py-3">Available</th>
						<th class="px-4 py-3">Visibility</th>
						<th class="px-4 py-3 text-right">Actions</th>
					</tr>
				</thead>
				<tbody class="divide-y divide-stone-200">
					{#each products as p}
						<tr>
							<td class="px-4 py-3 font-semibold text-stone-900">{p.name}</td>
							<td class="px-4 py-3 text-stone-600">{p.category_name}</td>
							<td class="px-4 py-3">{formatVnd(p.price)}</td>
							<td class="px-4 py-3">{p.available_stock} / {p.stock}</td>
							<td class="px-4 py-3">
								<span class="rounded-full px-2.5 py-0.5 text-xs font-medium {p.is_published ? 'bg-emerald-50 text-emerald-700' : 'bg-stone-100 text-stone-500'}">
									{p.is_published ? 'Published' : 'Hidden'}
								</span>
							</td>
							<td class="px-4 py-3 text-right space-x-2 whitespace-nowrap">
								<a href="/admin/products/{p.product_id}/edit" class="text-brand-600 hover:underline">Edit</a>
								<a href="/admin/products/{p.product_id}/options" class="text-stone-600 hover:underline">Options</a>
								<button type="button" on:click={() => toggleVisibility(p)} class="text-amber-700 hover:underline">
									{p.is_published ? 'Hide' : 'Publish'}
								</button>
								<button type="button" on:click={() => (pendingDeleteId = p.product_id)} class="text-red-600 hover:underline">
									Delete
								</button>
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		{/if}
	</div>
</div>

{#if pendingDeleteId !== null}
	<div class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
		<div class="card max-w-md w-full p-6 space-y-4">
			<h3 class="text-lg font-bold text-stone-900">Confirm Delete</h3>
			<p class="text-sm text-stone-600">
				Are you sure you want to delete this product? If it appears in existing orders, it will be hidden instead.
			</p>
			<div class="flex justify-end gap-2">
				<button type="button" on:click={() => (pendingDeleteId = null)} class="btn-secondary">Cancel</button>
				<button type="button" on:click={confirmDelete} class="btn-danger">Confirm Delete</button>
			</div>
		</div>
	</div>
{/if}
