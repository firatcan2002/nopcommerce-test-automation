# Installation findings

## SETUP-01 — PostgreSQL sample installation interrupted

**Environment** Local nopCommerce 5.00.2 Windows x64 package, PostgreSQL 18.4, pre-created project database.

**Expected** The installer creates the schema and imports the sample catalog.

**Observed** The initial run failed on missing citext. Later attempts encountered a type mapping error, an unavailable DATETIME2FROMPARTS function during currency import and a null key during sample import. Concurrent installer progress requests coincided with guest rows without email. The precise cause of the null key has not been isolated.

**Resolution on this workstation** Preserve the partial databases. Prepare an isolated database with citext and pgcrypto enabled and a database-local timestamp compatibility function for the eight integer arguments. Run the installer on an unused loopback port without concurrent progress requests, opt out of newsletters and restore the intended store URL before restart.

**Verification** SQL confirmed 47 published products, 16 published categories and an active administrator. All five storefront tests passed headlessly and in visible slow mode. The workaround is local. No upstream application fix is claimed.
