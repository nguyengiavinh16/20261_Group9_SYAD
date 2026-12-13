<script lang="ts">
	export let currentStatus: string = 'Pending Confirmation';

	const steps = [
		'Pending Confirmation',
		'Confirmed',
		'In Preparation',
		'Shipped',
		'Completed'
	];

	$: isTerminalNegative = currentStatus === 'Rejected' || currentStatus === 'Cancelled';
	$: activeIndex = steps.indexOf(currentStatus);
</script>

{#if isTerminalNegative}
	<div class="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm font-semibold text-red-700">
		Order Status: {currentStatus}
	</div>
{:else}
	<div class="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-stone-200 bg-stone-50 p-4">
		{#each steps as step, idx}
			<div class="flex items-center gap-2">
				<div
					class="flex h-7 w-7 items-center justify-center rounded-full text-xs font-bold {idx <= activeIndex
						? 'bg-brand-600 text-white'
						: 'bg-stone-200 text-stone-500'}"
				>
					{idx + 1}
				</div>
				<span
					class="text-xs font-medium sm:text-sm {idx <= activeIndex
						? 'text-brand-900 font-semibold'
						: 'text-stone-400'}"
				>
					{step}
				</span>
			</div>
			{#if idx < steps.length - 1}
				<div class="hidden h-0.5 flex-1 sm:block {idx < activeIndex ? 'bg-brand-500' : 'bg-stone-200'}"></div>
			{/if}
		{/each}
	</div>
{/if}
