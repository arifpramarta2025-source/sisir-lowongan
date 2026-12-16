// Jobstreet: hasil pencarian tidak bisa diambil dengan curl (Cloudflare 403), jadi dibaca lewat browser bawaan.
// Cara pakai (oleh Claude):
//   1. navigate ke https://id.jobstreet.com/id/<kata-kunci>-jobs/<wilayah dari profil.json: pencarian.jobstreet_wilayah>?daterange=7&sortmode=ListedDate&page=N
//      (ulangi untuk setiap wilayah di daftar; kalau wilayah sudah memuat ?distance=10, sambung sisanya dengan &.
//      Untuk wilayah tambahan cukup 3–4 kata kunci utama supaya tidak cepat kena 429 Cloudflare)
//      (kata kunci: spasi jadi tanda hubung, mis. data-analyst; lihat sumber.md)
//   2. jalankan isi file ini dengan javascript_tool -> array baris
//   3. kumpulkan semua halaman, simpan sebagai sisir/YYYYMMDD/mentah_jobstreet.json (format sama dengan sisir_api.py)
// Detail lowongan (/id/job/ID) BISA dengan curl, jadi ambil_jd.py yang mengurusnya.
(() => {
  const t = (el, a) => (el.querySelector(`[data-automation="${a}"]`) || {}).innerText || '';
  return [...document.querySelectorAll('article[data-automation="normalJob"], article[data-card-type="JobCard"]')].map(c => {
    const a = c.querySelector('a[data-automation="jobTitle"]') || c.querySelector('a[href*="/job/"]');
    const id = (a && a.href.match(/\/job\/(\d+)/) || [])[1] || c.dataset.jobId || '';
    return {
      sumber: 'Jobstreet',
      judul: t(c, 'jobTitle'),
      perusahaan: t(c, 'jobCompany') || 'tidak disebut',
      lokasi: [...c.querySelectorAll('[data-automation="jobLocation"]')].map(x => x.innerText).join(', '),
      gaji: t(c, 'jobSalary'),
      tanggal: t(c, 'jobListingDate'),
      extra: t(c, 'jobShortDescription'),
      deskripsi: '',
      link: id ? `https://id.jobstreet.com/id/job/${id}` : (a ? a.href.split('?')[0] : ''),
    };
  }).filter(r => r.link);
})();
