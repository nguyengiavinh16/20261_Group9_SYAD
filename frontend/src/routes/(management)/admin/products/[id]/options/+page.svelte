<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { ApiError, apiFetch, formatVnd } from '$lib/api';

	let product: any = null;
	let options: any[] = [];
	let editingId: number | null = null;
	let name = '';
	let type: 'choice' | 'text' = 'choice';
	let valuesOrLength = '';
	let surcharge = 0;
	let isRequired = false;
	let errorMsg = '';
	let loading = true;

	$: productId = Number($page.params.id);

	async function loadOptions() {
		loading = true;
		try {
			const res = await apiFetch(`/api/admin/products/${productId}/options`);
			product = res.product;
			options = res.options;
		} finally {
			loading = false;
		}
	}

	onMount(loadOptions);

	function resetForm() {
		editingId = null;
		name = '';
		type = 'choice';
		valuesOrLength = '';
		surcharge = 0;
		isRequired = false;
		errorMsg = '';
	}

	function startEdit(opt: any) {
		editingId = opt.option_id;
		name = opt.name;
		type = opt.type;
		valuesOrLength = opt.type === 'choice' ? (opt.allowed_values || []).join(', ') : String(opt.max_length || 30);
		surcharge = opt.surcharge;
		isRequired = opt.is_required;
		errorMsg = '';
	}

	async function saveOption() {
		errorMsg = '';
		try {
			const body: any = {
				option_id: editingId,
				name: name.trim(),
				type,
				surcharge: Number(surcharge),
				is_required: isRequired,
				allowed_values: type === 'choice' ? valuesOrLength.split(',').map((s) => s.trim()).filter(Boolean) : null,
				max_length: type === 'text' ? Number(valuesOrLength) || 50 : null
			};
			await apiFetch(`/api/admin/products/${productId}/options`, {
				method: 'POST',
				body: JSON.stringify(body)
			});
			resetForm();
			await loadOptions();
		} catch (e: any) {
			errorMsg = e instanceof ApiError ? e.message : 'Unable to save option.';
		}
	}

	async function deleteOption(optionId: number) {
		await apiFetch(`/api/admin/options/${optionId}`, { method: 'DELETE' });
		await loadOptions();
	}
</script>

<div class="space-y-6">
	<div class="flex flex-wrap items-center justify-between gap-2">
		<div>
			<h1 class="text-2xl font-bold text-stone-900">Customization Options</h1>
			{#if product}<p class="text-sm text-stone-500">Product: {product.name}</p>{/if}
		</div>
		<a href="/admin/products/{productId}/edit" class="btn-secondary">← Back to Product</a>
	</div>

	<div class="card overflow-x-auto">
		{#if loading}
			<div class="p-6 text-sm text-stone-500">Loading...</div>
		{:else}
			<table class="w-full text-left text-sm">
				<thead class="border-b border-stone-200 bg-stone-50 text-xs uppercase text-stone-500">
					<tr>
						<th class="px-4 py-3">Option</th>
						<th class="px-4 py-3">Type</th>
						<th class="px-4 py-3">Allowed Values / Max Length</th>
						<th class="px-4 py-3">Surcharge</th>
						<th class="px-4 py-3">Required</th>
						<th class="px-4 py-3 text-right">Actions</th>
					</tr>
				</thead>
				<tbody class="divide-y divide-stone-200">
					{#each options as opt}
						<tr>
							<td class="px-4 py-3 font-medium text-stone-900">{opt.name}</td>
							<td class="px-4 py-3">{opt.type}</td>
							<td class="px-4 py-3 text-stone-600">
								{opt.type === 'choice' ? opt.allowed_values.join(', ') : `Max ${opt.max_length} chars`}
							</td>
							<td class="px-4 py-3">{formatVnd(opt.surcharge)}</td>
							<td class="px-4 py-3">{opt.is_required ? 'Yes' : 'No'}</td>
							<td class="px-4 py-3 text-right space-x-2">
								<button type="button" on:click={() => startEdit(opt)} class="text-brand-600 hover:underline">Edit</button>
								<button type="button" on:click={() => deleteOption(opt.option_id)} class="text-red-600 hover:underline">Delete</button>
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		{/if}
	</div>

	<form on:submit|preventDefault={saveOption} class="card space-y-4 p-6">
		<h2 class="text-lg font-bold text-stone-900">{editingId ? 'Edit Option' : 'Add Option'}</h2>
		<div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
			<div>
				<label class="block text-sm font-medium text-stone-700" for="oname">Option Name *</label>
				<input id="oname" bind:value={name} required class="input-field mt-1" />
			</div>
			<div>
				<label class="block text-sm font-medium text-stone-700" for="otype">Type *</label>
				<select id="otype" bind:value={type} class="input-field mt-1">
					<option value="choice">choice</option>
					<option value="text">text</option>
				</select>
			</div>
			<div>
				<label class="block text-sm font-medium text-stone-700" for="oval">
					{type === 'choice' ? 'Allowed Values (comma-separated) *' : 'Max Length (chars) *'}
				</label>
				<input id="oval" bind:value={valuesOrLength} required class="input-field mt-1" placeholder={type === 'choice' ? 'Small, Medium, Large' : '30'} />
			</div>
			<div>
				<label class="block text-sm font-medium text-stone-700" for="osur">Surcharge (VND)</label>
				<input id="osur" type="number" min="0" bind:value={surcharge} class="input-field mt-1" />
			</div>
		</div>
		<label class="flex items-center gap-2 text-sm text-stone-700">
			<input type="checkbox" bind:checked={isRequired} class="rounded border-stone-300" />
			Required option
		</label>
		{#if errorMsg}
			<div class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{errorMsg}</div>
		{/if}
		<div class="flex gap-2">
			<button type="submit" class="btn-primary">{editingId ? 'Update Option' : 'Add Option'}</button>
			{#if editingId}<button type="button" on:click={resetForm} class="btn-secondary">Cancel</button>{/if}
		</div>
	</form>
</div>
