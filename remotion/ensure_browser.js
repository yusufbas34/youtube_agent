// Docker build sırasında Remotion'ın headless Chrome'unu önceden indirir,
// böylece ilk gerçek render çağrısı (prod'da) beklemek zorunda kalmaz.
const {ensureBrowser} = require('@remotion/renderer');

ensureBrowser()
	.then((status) => {
		console.log('Remotion headless browser hazır:', status);
	})
	.catch((err) => {
		console.error('Remotion browser indirilemedi (render yine de denenecek):', err);
		process.exit(0); // build'i kırma — runtime'da fallback zaten var
	});
