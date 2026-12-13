<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { ApiError, apiFetch, formatDate, formatVnd } from '$lib/api';
	import { refreshCartCount } from '$lib/stores/session';

	let product: any = null;
	let options: any[] = [];
	let reviews: any[] = [];
	let averageRating = 0;
	let enteredValues: Record<number, string> = {};
	let quantity = 1;
	let selectedImageIdx = 0;
	let loading = true;
	let errorMsg = '';
	let successMsg = '';
	let adding = false;

	$: unitPrice = (() => {
		if (!product) return 0;
		let total = product.price;
		for (const opt of options) {
			const val = (enteredValues[opt.option_id] || '').trim();
			if (val) total += opt.surcharge || 0;
		}
		return total;
	})();

	onMount(async () => {
		loading = true;
		try {
			const id = $page.params.id;
			const res = await apiFetch(`/api/catalog/products/${id}`);
			product = res.product;
			options = res.options;
			reviews = res.reviews;
			averageRating = res.average_rating;
			for (const opt of options) {
				enteredValues[opt.option_id] = opt.type === 'choice' && opt.is_required && opt.allowed_values.length > 0 ? opt.allowed_values[0] : '';
			}
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to load product.';
		} finally {
			loading = false;
		}
	});

	async function handleAddToCart() {
		errorMsg = '';
		successMsg = '';
		if (!product) return;

		for (const opt of options) {
			const val = (enteredValues[opt.option_id] || '').trim();
			if (opt.is_required && !val) {
				errorMsg = `Please provide '${opt.name}'.`;
				return;
			}
			if (opt.type === 'text' && opt.max_length && val.length > opt.max_length) {
				errorMsg = `'${opt.name}' exceeds ${opt.max_length} characters.`;
				return;
			}
		}

		adding = true;
		try {
			const selected_options = options
				.map((o) => ({ option_id: o.option_id, value: (enteredValues[o.option_id] || '').trim() }))
				.filter((x) => x.value.length > 0);

			const res = await apiFetch('/api/cart/items', {
				method: 'POST',
				body: JSON.stringify({
					product_id: product.product_id,
					quantity,
					selected_options
				})
			});
			await refreshCartCount();
			successMsg = res.notice || 'Added to cart!';
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Failed to add item.';
		} finally {
			adding = false;
		}
	}
</script>

{#if loading}
	<div class="py-12 text-center text-sm text-stone-500">Loading product...</div>
{:else if !product}
	<div class="card p-8 text-center text-red-600">{errorMsg || 'Product not found.'}</div>
{:else}
	<div class="space-y-10">
		<div class="grid grid-cols-1 gap-8 md:grid-cols-2">
			<div class="space-y-3">
				<div class="card aspect-[4/3] overflow-hidden bg-stone-100">
					{#if product.images.length > 0}
						<img src={product.images[selectedImageIdx]} alt={product.name} class="h-full w-full object-cover" />
					{:else}
						<div class="flex h-full items-center justify-center text-stone-400">No image</div>
					{/if}
				</div>
				{#if product.images.length > 1}
					<div class="flex gap-2 overflow-x-auto">
						{#each product.images as img, i}
							<button
								type="button"
								on:click={() => (selectedImageIdx = i)}
								class="h-16 w-20 overflow-hidden rounded-lg border-2 {i === selectedImageIdx ? 'border-brand-600' : 'border-transparent'}"
							>
								<img src={img} alt="thumb" class="h-full w-full object-cover" />
							</button>
						{/each}
					</div>
				{/if}
			</div>

			<div class="space-y-5">
				<div>
					<span class="text-xs font-semibold uppercase tracking-wide text-brand-600">{product.category_name}</span>
					<h1 class="mt-1 text-2xl font-bold text-stone-900 sm:text-3xl">{product.name}</h1>
					<div class="mt-2 flex flex-wrap items-center gap-3 text-sm text-stone-600">
						<span>⭐ {averageRating > 0 ? `${averageRating}/5 (${reviews.length} reviews)` : 'No reviews yet'}</span>
						<span>•</span>
						<span>Lead time: {product.lead_time_days} day(s)</span>
						<span>•</span>
						{#if product.is_in_stock}
							<span class="font-medium text-emerald-700">Available: {product.available_stock}</span>
						{:else}
							<span class="font-semibold text-red-600">Out of stock</span>
						{/if}
					</div>
				</div>

				<div class="text-2xl font-bold text-brand-700">{formatVnd(unitPrice)}</div>
				<p class="whitespace-pre-line text-sm leading-relaxed text-stone-700">{product.description}</p>

				{#if options.length > 0}
					<div class="space-y-4 rounded-xl border border-stone-200 bg-stone-50 p-4">
						<h3 class="text-sm font-semibold text-stone-800">Customization Options</h3>
						{#each options as opt}
							<div>
								<label for="opt-{opt.option_id}" class="block text-sm font-medium text-stone-700">
									{opt.name}
									{#if opt.is_required}<span class="text-red-500">*</span>{/if}
									{#if opt.surcharge > 0}
										<span class="text-xs text-brand-600">(+{formatVnd(opt.surcharge)})</span>
									{/if}
								</label>
								{#if opt.type === 'choice'}
									<select id="opt-{opt.option_id}" bind:value={enteredValues[opt.option_id]} class="input-field mt-1">
										{#if !opt.is_required}<option value="">-- Optional --</option>{/if}
										{#each opt.allowed_values as val}
											<option value={val}>{val}</option>
										{/each}
									</select>
								{:else}
									<input
										id="opt-{opt.option_id}"
										type="text"
										maxlength={opt.max_length || 200}
										bind:value={enteredValues[opt.option_id]}
										placeholder={opt.max_length ? `Max ${opt.max_length} characters` : 'Enter text'}
										class="input-field mt-1"
									/>
								{/if}
							</div>
						{/each}
					</div>
				{/if}

				{#if errorMsg}
					<div class="rounded-lg bg-red-50 px-4 py-2.5 text-sm text-red-700">{errorMsg}</div>
				{/if}
				{#if successMsg}
					<div class="flex items-center justify-between rounded-lg bg-emerald-50 px-4 py-2.5 text-sm text-emerald-700">
						<span>{successMsg}</span>
						<a href="/cart" class="font-semibold underline">View Cart</a>
					</div>
				{/if}

				<div class="flex items-center gap-3">
					<input
						type="number"
						min="1"
						max={Math.max(1, product.available_stock)}
						bind:value={quantity}
						disabled={!product.is_in_stock}
						class="input-field w-24 text-center"
					/>
					<button
						type="button"
						disabled={!product.is_in_stock || adding}
						on:click={handleAddToCart}
						class="btn-primary flex-1 py-2.5"
					>
						{product.is_in_stock ? (adding ? 'Adding...' : 'Add to Cart') : 'Out of stock'}
					</button>
				</div>
			</div>
		</div>

		<section class="space-y-4">
			<h2 class="text-xl font-bold text-stone-900">Customer Reviews ({reviews.length})</h2>
			{#if reviews.length === 0}
				<p class="text-sm text-stone-500">No published reviews for this product yet.</p>
			{:else}
				<div class="space-y-3">
					{#each reviews as rev}
						<div class="card p-4">
							<div class="flex items-center justify-between text-sm">
								<span class="font-semibold text-stone-900">{rev.customer_name}</span>
								<span class="text-xs text-stone-400">{formatDate(rev.created_at)}</span>
							</div>
							<div class="mt-1 text-amber-500 text-sm">{'★'.repeat(rev.rating)}{'☆'.repeat(5 - rev.rating)}</div>
							{#if rev.comment}
								<p class="mt-2 text-sm text-stone-700">{rev.comment}</p>
							{/if}
							{#if rev.reply}
								<div class="mt-3 rounded-lg bg-brand-50 p-3 text-sm text-stone-700">
									<span class="font-semibold text-brand-800">Shop Reply:</span> {rev.reply}
								</div>
							{/if}
						</div>
					{/each}
				</div>
			{/if}
		</section>
	</div>
{/if}
