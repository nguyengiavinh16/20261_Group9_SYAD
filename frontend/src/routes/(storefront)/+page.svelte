<script lang="ts">
	import { onMount } from 'svelte';
	import { apiFetch, formatVnd } from '$lib/api';

	interface Category {
		category_id: number;
		name: string;
	}
	interface Product {
		product_id: number;
		name: string;
		category_name: string;
		price: number;
		images: string[];
		lead_time_days: number;
		available_stock: number;
		is_in_stock: boolean;
	}

	let products: Product[] = [];
	let categories: Category[] = [];
	let keyword = '';
	let selectedCategoryId = '';
	let inStockOnly = false;
	let currentPage = 1;
	let totalPages = 1;
	let loading = true;

	async function loadCatalog(page = 1) {
		loading = true;
		try {
			const params = new URLSearchParams();
			params.set('page', String(page));
			if (keyword.trim()) params.set('keyword', keyword.trim());
			if (selectedCategoryId) params.set('category_id', selectedCategoryId);
			if (inStockOnly) params.set('in_stock_only', 'true');

			const res = await apiFetch<{
				products: Product[];
				categories: Category[];
				current_page: number;
				total_pages: number;
			}>(`/api/catalog/products?${params.toString()}`);

			products = res.products;
			categories = res.categories;
			currentPage = res.current_page;
			totalPages = res.total_pages;
		} finally {
			loading = false;
		}
	}

	onMount(() => {
		loadCatalog(1);
	});
</script>

<div class="space-y-6">
	<section class="rounded-2xl bg-gradient-to-r from-brand-100 via-brand-50 to-amber-50 p-6 sm:p-8 border border-brand-200/70">
		<h1 class="text-2xl font-bold text-brand-900 sm:text-3xl">Crafted with Care, Personalized for You</h1>
		<p class="mt-2 max-w-2xl text-sm text-stone-700 sm:text-base">
			Explore handcrafted ceramics, macrame, leather journals, and botanical soy candles. Customize sizes, colors, or personal engravings directly when ordering.
		</p>
	</section>

	<form
		on:submit|preventDefault={() => loadCatalog(1)}
		class="card flex flex-col gap-3 p-4 sm:flex-row sm:items-center"
	>
		<input
			type="text"
			bind:value={keyword}
			placeholder="Search products, materials..."
			class="input-field flex-1"
		/>
		<select bind:value={selectedCategoryId} on:change={() => loadCatalog(1)} class="input-field sm:w-48">
			<option value="">All Categories</option>
			{#each categories as cat}
				<option value={String(cat.category_id)}>{cat.name}</option>
			{/each}
		</select>
		<label class="flex items-center gap-2 text-sm text-stone-700 whitespace-nowrap">
			<input type="checkbox" bind:checked={inStockOnly} on:change={() => loadCatalog(1)} class="rounded border-stone-300 text-brand-600" />
			In stock only
		</label>
		<button type="submit" class="btn-primary">Search</button>
	</form>

	{#if loading}
		<div class="py-12 text-center text-sm text-stone-500">Loading catalog...</div>
	{:else if products.length === 0}
		<div class="card p-12 text-center">
			<p class="text-base font-medium text-stone-700">No products match your search or filter.</p>
			<button
				type="button"
				on:click={() => {
					keyword = '';
					selectedCategoryId = '';
					inStockOnly = false;
					loadCatalog(1);
				}}
				class="btn-secondary mt-4"
			>
				Reset Filters
			</button>
		</div>
	{:else}
		<div class="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
			{#each products as product}
				<a href="/products/{product.product_id}" class="card group overflow-hidden transition hover:-translate-y-0.5 hover:shadow-md">
					<div class="aspect-[4/3] w-full overflow-hidden bg-stone-100">
						{#if product.images.length > 0}
							<img src={product.images[0]} alt={product.name} class="h-full w-full object-cover transition group-hover:scale-105" />
						{:else}
							<div class="flex h-full items-center justify-center text-xs text-stone-400">No image</div>
						{/if}
					</div>
					<div class="p-4">
						<span class="text-xs font-medium text-brand-600">{product.category_name}</span>
						<h2 class="mt-1 line-clamp-1 font-semibold text-stone-900">{product.name}</h2>
						<div class="mt-3 flex items-center justify-between">
							<span class="text-base font-bold text-brand-700">{formatVnd(product.price)}</span>
							{#if product.is_in_stock}
								<span class="rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-medium text-emerald-700">
									In stock ({product.available_stock})
								</span>
							{:else}
								<span class="rounded-full bg-stone-100 px-2.5 py-0.5 text-xs font-medium text-stone-500">
									Out of stock
								</span>
							{/if}
						</div>
					</div>
				</a>
			{/each}
		</div>

		{#if totalPages > 1}
			<div class="flex items-center justify-center gap-2 pt-4">
				<button
					type="button"
					disabled={currentPage <= 1}
					on:click={() => loadCatalog(currentPage - 1)}
					class="btn-secondary"
				>
					Previous
				</button>
				<span class="px-3 text-sm text-stone-600">Page {currentPage} / {totalPages}</span>
				<button
					type="button"
					disabled={currentPage >= totalPages}
					on:click={() => loadCatalog(currentPage + 1)}
					class="btn-secondary"
				>
					Next
				</button>
			</div>
		{/if}
	{/if}
</div>
