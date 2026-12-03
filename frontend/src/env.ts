import { defineEnvVars } from '@sveltejs/kit/env';

export const variables = defineEnvVars({
	PUBLIC_API_URL: {
		description:
			'Address of the backend API, without a trailing slash, e.g. http://localhost:8000',
		// The browser calls the API, so the page needs to know its address.
		public: true,
		// Built into the site: a static site has no server to read it when the page loads.
		static: true
	}
});
