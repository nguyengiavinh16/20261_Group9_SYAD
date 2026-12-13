<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { ApiError, apiFetch } from '$lib/api';

	export let productId: number | null = null;

	let categories: any[] = [];
	let name = '';
	let categoryId = 1;
	let price = 0;
	let initialStock = 0;
	let leadTimeDays = 2;
	let description = '';
	let images: string[] = [];
	let isPublished = true;
	let loading = true;
	let saving = false;
	let uploading = false;
	let errorMsg = '';

	$: isEdit = productId !== null;

	onMount(async () => {
		loading = true;
		try {
			if (isEdit && productId !== null) {
				const res = await apiFetch(`/api/admin/products/${productId}`);
				categories = res.categories;
				const p = res.product;
				name = p.name;
				categoryId = p.category_id;
				price = p.price;
				initialStock = p.stock;
				leadTimeDays = p.lead_time_days;
				description = p.description;
				images = p.images || [];
				isPublished = p.is_published;
			} else {
				const res = await apiFetch('/api/catalog/categories');
				categories = res.categories;
				if (categories.length > 0) categoryId = categories[0].category_id;
			}
		} finally {
			loading = false;
		}
	});

	async function handleImageUpload(e: Event) {
		const input = e.target as HTMLInputElement;
		const file = input.files?.[0];
		if (!file) return;
		errorMsg = '';
		uploading = true;
		try {
			const fd = new FormData();
			fd.append('file', file);
			const res = await apiFetch<{ image_path: string }>('/api/admin/products/upload-image', {
				method: 'POST',
				body: fd
			});
			images = [...images, res.image_path];
		} catch (err: any) {
			errorMsg = err instanceof ApiError ? err.message : 'Image upload failed.';
		} finally {
			uploading = false;
			input.value = '';
		}
	}

	function removeImage(path: string) {
		images = images.filter((p) => p !== path);
	}

	async function handleSave() {
		errorMsg = '';
		saving = true;
		try {
			if (isEdit && productId !== null) {
				await apiFetch(`/api/admin/products/${productId}`, {
					method: 'PUT',
					body: JSON.stringify({
						name: name.trim(),
						description: description.trim(),
						images,
						price: Number(price),
						category_id: Number(categoryId),
						lead_time_days: Number(leadTimeDays)
					})
				});
			} else {
				await apiFetch('/api/admin/products', {
					method: 'POST',
					body: JSON.stringify({
						name: name.trim(),
						description: description.trim(),
						images,
						price: Number(price),
						category_id: Number(categoryId),
						lead_time_days: Number(leadTimeDays),
						initial_stock: Number(initialStock),
						is_published: isPublished
					})
				});
			}
			await goto('/admin/products');
		} catch (err: any) {
			errorMsg = err instanceof ApiError ? err.message : 'Unable to save product.';
		} finally {
			saving = false;
		}
	}
</script>

<div class="mx-auto max-w-3xl space-y-6">
	<div class="flex items-center justify-between">
		<h1 class="text-2xl font-bold text-stone-900">{isEdit ? 'Edit Product' : 'Add Product'}</h1>
		{#if isEdit && productId !== null}
			<a href="/admin/products/{productId}/options" class="btn-secondary">Customization Options →</a>
		{/if}
	</div>

	{#if loading}
		<div class="py-10 text-center text-sm text-stone-500">Loading form...</div>
	{:else}
		<form on:submit|preventDefault={handleSave} class="card space-y-5 p-6">
			<div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
				<div class="sm:col-span-2">
					<label class="block text-sm font-medium text-stone-700" for="pname">Product Name *</label>
					<input id="pname" bind:value={name} required class="input-field mt-1" />
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="pcat">Category *</label>
					<select id="pcat" bind:value={categoryId} class="input-field mt-1">
						{#each categories as c}
							<option value={c.category_id}>{c.name}</option>
						{/each}
					</select>
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="pprice">Base Price (VND) *</label>
					<input id="pprice" type="number" min="0" bind:value={price} required class="input-field mt-1" />
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="pstock">
						{isEdit ? 'Stock (read-only; adjust in Stock page)' : 'Initial Stock *'}
					</label>
					<input id="pstock" type="number" min="0" bind:value={initialStock} disabled={isEdit} required class="input-field mt-1 disabled:bg-stone-100" />
				</div>
				<div>
					<label class="block text-sm font-medium text-stone-700" for="plead">Lead Time (days) *</label>
					<input id="plead" type="number" min="0" bind:value={leadTimeDays} required class="input-field mt-1" />
				</div>
				<div class="sm:col-span-2">
					<label class="block text-sm font-medium text-stone-700" for="pdesc">Description</label>
					<textarea id="pdesc" rows="4" bind:value={description} class="input-field mt-1"></textarea>
				</div>
				<div class="sm:col-span-2 space-y-2">
					<label class="block text-sm font-medium text-stone-700" for="pimg">Product Images</label>
					<input id="pimg" type="file" accept=".png,.jpg,.jpeg,.webp" on:change={handleImageUpload} disabled={uploading} class="block text-sm text-stone-600" />
					{#if images.length > 0}
						<div class="flex flex-wrap gap-3 pt-2">
							{#each images as img}
								<div class="relative h-20 w-24 overflow-hidden rounded-lg border border-stone-200">
									<img src={img} alt="preview" class="h-full w-full object-cover" />
									<button
										type="button"
										on:click={() => removeImage(img)}
										class="absolute right-1 top-1 rounded bg-black/60 px-1.5 text-xs text-white"
									>×</button>
								</div>
							{/each}
						</div>
					{/if}
				</div>

				{#if !isEdit}
					<label class="flex items-center gap-2 text-sm text-stone-700">
						<input type="checkbox" bind:checked={isPublished} class="rounded border-stone-300" />
						Publish immediately on storefront
					</label>
				{/if}
			</div>

			{#if errorMsg}
				<div class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{errorMsg}</div>
			{/if}

			<div class="flex gap-3">
				<button type="submit" disabled={saving || uploading} class="btn-primary">
					{saving ? 'Saving...' : 'Save Product'}
				</button>
				<a href="/admin/products" class="btn-secondary">Cancel</a>
			</div>
		</form>
	{/if}
</div>
