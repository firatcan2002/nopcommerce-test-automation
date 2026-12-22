# Publication and licensing checklist

## Current status

The repository is private. Stage 8.2 prepares documentation and evidence. Publication, permanent Git identity configuration, history replacement and a project license require the owner's decision.

## Commit-email privacy (H-01)

The commit history contains personal email metadata in both author and committer fields. The Stage 8.2 review found nine affected commits before the documentation commit. Changing the current commit address affects future commits only. The individual address is intentionally omitted. The Stage 8.2 documentation commit uses the authenticated owner's ID-based GitHub noreply address for that commit alone; permanent repository configuration remains pending.

### Future commits

1. In GitHub account **Settings > Emails**, obtain the exact GitHub-provided noreply address. Enable email privacy and, if desired, the option blocking pushes that expose a private email.
2. Configure this repository specifically to avoid affecting other local projects.

   ```powershell
   git config --local user.email 'YOUR_GITHUB_NOREPLY_ADDRESS'
   ```

3. Verify both new author and committer addresses without displaying the old personal email.

   ```powershell
   git log -1 --format='%ae%n%ce' |
       ForEach-Object { $_ -like '*@users.noreply.github.com' }
   ```

Sources: [GitHub commit email documentation](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address), [noreply address formats](https://docs.github.com/en/account-and-profile/reference/email-addresses-reference).

### Existing historical metadata

Owner approval is required for history replacement. Suggested procedure:

1. Keep the repository private, coordinate with everyone who has access or a clone, and freeze history-changing work. Record the current references.
2. Make a private backup and a separate disposable clone. Inventory all available branches, tags and reachable commits, checking author, committer and tagger metadata, commit messages and file contents. Suppress personal values in logs and shared output.
3. In the disposable clone only, prepare a private mailmap mapping the old author and committer address to the verified noreply address. Use a maintained history-rewriting tool such as [git-filter-repo](https://github.com/newren/git-filter-repo) with its mailmap facility. Keep the map outside tracked files. Inspect tagger metadata and any additional affected identities.
4. Verify the sanitized history by comparing full tracked source trees, test identifiers and documentation with the approved original. Check all refs and reachable metadata for the old address without printing it. Record the old-to-new provenance mapping privately because commit hashes and existing report references will change.
5. Decide whether to replace the existing remote history or create a distinct clean publication repository. A clean publication repository allows the original history to remain private without a force push, but requires separate approval and a new audited history. If replacement is authorized later, coordinate explicit remote-update approval, branch protection, re-cloning and any GitHub support to address residual exposure.
6. Before any visibility change, verify the remote refs, recheck file contents and metadata, and address any old copies as far as feasible. A rewrite cannot recall independently retained copies.

No history rewrite or force push is part of Stage 8.2. See [GitHub's history cleanup guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).

## License recommendation (L-05)

**Proposed license: MIT**, subject to owner approval and confirmation of ownership of the original automation code. It is a concise permissive license that allows reuse, modification and redistribution provided applicable notices are preserved. See [MIT license overview and text](https://choosealicense.com/licenses/mit/).

The project uses black-box browser automation of a separately installed nopCommerce instance. The release's [nopCommerce Public License v4.0](https://github.com/nopSolutions/nopCommerce/blob/release-5.00.2/LICENSE.md) combines AGPLv3 with additional attribution terms. Preserve upstream attribution. Its source, binaries, database, commercial plugins and catalog assets are independently licensed and outside the proposed MIT grant. Dependencies also retain their own licenses.

No project `LICENSE` file or license declaration will be added until the owner approves the license and copyright attribution. The proposal grants no license for third-party material. Check institutional or contributor ownership obligations before licensing the project.

## Report evidence (L-04)

Only two static PNG images are intended for the repository:

- [Allure Overview](images/allure-overview.png)
- [Allure Suites](images/allure-suites.png)

Both were captured from `test-results/phase8-1-full/allure-report/index.html`, the recorded full Headless run of the Stage 8.1 validated automation snapshot. The selected views contain aggregate counts and test module names. Individual test details, host labels, browser attachments, filesystem paths and raw logs are excluded from the images.

The source report remains private. Fresh evidence should undergo the same visual and image metadata review before publication. Review or redact screenshots containing customer records, machine identifiers, local paths, credentials or independently licensed storefront assets.

## Remaining release decisions and verification

| Item | Status |
| --- | --- |
| H-01 — Historic personal commit metadata | Open; owner-approved future noreply configuration and history handling are required. |
| H-03 — Reproducibility | Reconstruction documented; clean second-machine validation remains open. |
| M-05 — Requirement provenance | Documented in [traceability](traceability.md). Unverified business criteria and implementation baselines remain explicitly identified. |
| L-04 — Public report evidence | Aggregate PNGs prepared; raw reports must stay outside Git. |
| L-05 — License | MIT proposed; owner approval and copyright attribution required. |
| Environment limitations | Physical offline operation, reboot rehearsal and full firewall-level server isolation are unverified. |
| Public GitHub visibility | Pending a final file/history privacy review and explicit owner authorization. |

Keep the local review report, secrets and database state out of Git. Before publication, also check ignored files and repository history for secrets, personal information, generated reports, third-party assets and unapproved license material. Completion of the documentation alone does not authorize a visibility change.
