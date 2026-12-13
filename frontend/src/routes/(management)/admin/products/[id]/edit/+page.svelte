<script lang="ts">
	import { page } from '$app/stores';
	import ProductForm from '$lib/components/ProductForm.svelte';

	$: id = Number($page.params.id);
</script>

<ProductForm productId={id} />
