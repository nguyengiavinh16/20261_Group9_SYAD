/** @type {import('tailwindcss').Config} */
export default {
	content: ['./src/**/*.{html,js,svelte,ts}'],
	theme: {
		extend: {
			colors: {
				brand: {
					50: '#fdf8f4',
					100: '#f7ece1',
					200: '#edd5be',
					500: '#b85d38',
					600: '#9e4b2a',
					700: '#7d3a20',
					900: '#3e2217'
				}
			}
		}
	},
	plugins: []
};
