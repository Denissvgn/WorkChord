# Load order

Topological module load / startup order and import-time side effects.

## Load order

<!-- Dependency-first order: each module loads after the internal modules it imports. -->

TypeScript binding imports are possible startup constraints: their emission depends on compiler settings. Guaranteed-erased type imports are excluded. This is a static projection, not an emitted-JavaScript execution trace.

1. [admin_read](modules/admin_read.md)
2. [agent_contract](modules/agent_contract.md)
3. [agent_key_file](modules/agent_key_file.md)
4. [autonomy_canonical](modules/autonomy_canonical.md)
5. [autonomy___init__](modules/autonomy___init__.md)
6. [loader](modules/loader.md)
7. [postgresql___init__](modules/postgresql___init__.md)
8. [topology](modules/topology.md)
9. [execution_mode](modules/execution_mode.md)
10. [signing](modules/signing.md)
11. [charter](modules/charter.md)
12. [contracts___init__](modules/contracts___init__.md)
13. [evidence](modules/evidence.md)
14. [leases](modules/leases.md)
15. [orchestration](modules/orchestration.md)
16. [preflight](modules/preflight.md)
17. [providers](modules/providers.md)
18. [status](modules/status.md)
19. [handoff](modules/handoff.md)
20. [build_identity](modules/build_identity.md)
21. [autonomy_server_acceptance](modules/autonomy_server_acceptance.md)
22. [acceptance_artifacts](modules/acceptance_artifacts.md)
23. [ci_scope](modules/ci_scope.md)
24. [agent_preflight](modules/agent_preflight.md)
25. [iteration_ci_jobs](modules/iteration_ci_jobs.md)
26. [iteration_ci](modules/iteration_ci.md)
27. [iteration_hook_process](modules/iteration_hook_process.md)
28. [iteration_profiles](modules/iteration_profiles.md)
29. [iteration_hooks](modules/iteration_hooks.md)
30. [iteration_reads](modules/iteration_reads.md)
31. [iteration_throttle](modules/iteration_throttle.md)
32. [iteration_wait_state](modules/iteration_wait_state.md)
33. [iteration_watch](modules/iteration_watch.md)
34. [reviewer_preflight](modules/reviewer_preflight.md)
35. [cli_server_acceptance](modules/cli_server_acceptance.md)
36. [validate_dex_registration](modules/validate_dex_registration.md)
37. [database_config](modules/database_config.md)
38. [database_migration_manifest](modules/database_migration_manifest.md)
39. [database_migration_cutover](modules/database_migration_cutover.md)
40. [cli_cutover](modules/cli_cutover.md)
41. [database_migration_closeout](modules/database_migration_closeout.md)
42. [cli_closeout](modules/cli_closeout.md)
43. [project_identity](modules/project_identity.md)
44. [allocation_identity](modules/allocation_identity.md)
45. [demo_mode](modules/demo_mode.md)
46. [config](modules/config.md)
47. [app_authority](modules/app_authority.md)
48. [local_admin_code](modules/local_admin_code.md)
49. [team_links](modules/team_links.md)
50. [20260928_0001_initial_schema](modules/20260928_0001_initial_schema.md)
51. [20260930_0002_profile_capacity](modules/20260930_0002_profile_capacity.md)
52. [20260930_0003_delivery_dependencies](modules/20260930_0003_delivery_dependencies.md)
53. [20260930_0004_discussion](modules/20260930_0004_discussion.md)
54. [20261003_0005_native_connections](modules/20261003_0005_native_connections.md)
55. [20261004_0006_delivery_observations](modules/20261004_0006_delivery_observations.md)
56. [20261004_0007_execution_usage](modules/20261004_0007_execution_usage.md)
57. [20261007_0008_time_entries](modules/20261007_0008_time_entries.md)
58. [20261008_0009_project_identity](modules/20261008_0009_project_identity.md)
59. [20261009_0010_allocation_identity](modules/20261009_0010_allocation_identity.md)
60. [20261009_0011_profile_identity](modules/20261009_0011_profile_identity.md)
61. [20261111_0012_session_work_profile](modules/20261111_0012_session_work_profile.md)
62. [20261111_0013_local_comment_authors](modules/20261111_0013_local_comment_authors.md)
63. [20261115_0014_observer_sessions](modules/20261115_0014_observer_sessions.md)
64. [20261116_0015_agdash_link_provider](modules/20261116_0015_agdash_link_provider.md)
65. [20261116_0016_runtime_observations](modules/20261116_0016_runtime_observations.md)
66. [20261116_0017_run_harness_session](modules/20261116_0017_run_harness_session.md)
67. [20261120_0018_review_provenance](modules/20261120_0018_review_provenance.md)
68. [20261121_0019_execution_planning_window](modules/20261121_0019_execution_planning_window.md)
69. [20261121_0020_annual_calendar_coverage](modules/20261121_0020_annual_calendar_coverage.md)
70. [20261124_0021_maintenance_windows](modules/20261124_0021_maintenance_windows.md)
71. [20261124_0022_capacity_adjustments](modules/20261124_0022_capacity_adjustments.md)
72. [20261124_0023_task_replacements](modules/20261124_0023_task_replacements.md)
73. [20261124_0024_delivery_dependency_target_branch](modules/20261124_0024_delivery_dependency_target_branch.md)
74. [20261126_0025_catalog_local_first](modules/20261126_0025_catalog_local_first.md)
75. [20261126_0026_review_record_kind](modules/20261126_0026_review_record_kind.md)
76. [20261126_0027_task_postponements](modules/20261126_0027_task_postponements.md)
77. [20261126_0028_team_runtime_identity](modules/20261126_0028_team_runtime_identity.md)
78. [20261126_0029_catalog_effort](modules/20261126_0029_catalog_effort.md)
79. [20261127_0030_task_supersession](modules/20261127_0030_task_supersession.md)
80. [20261127_0031_routing_qualification_keys](modules/20261127_0031_routing_qualification_keys.md)
81. [20261127_0032_routing_calibration_contracts](modules/20261127_0032_routing_calibration_contracts.md)
82. [20261127_0033_project_routing_conflict_mode](modules/20261127_0033_project_routing_conflict_mode.md)
83. [20261128_0035_github_merge_rule_scope](modules/20261128_0035_github_merge_rule_scope.md)
84. [20261128_0036_reviewed_task_version](modules/20261128_0036_reviewed_task_version.md)
85. [20261202_0036_iteration_closure](modules/20261202_0036_iteration_closure.md)
86. [20261202_0040_release_move_archive](modules/20261202_0040_release_move_archive.md)
87. [20261202_0041_release_deployments](modules/20261202_0041_release_deployments.md)
88. [20261202_0042_assignment_harness_sessions](modules/20261202_0042_assignment_harness_sessions.md)
89. [20261202_0043_run_harness_sessions](modules/20261202_0043_run_harness_sessions.md)
90. [20261202_0045_project_github_repositories](modules/20261202_0045_project_github_repositories.md)
91. [20261202_0046_task_merge_approvals](modules/20261202_0046_task_merge_approvals.md)
92. [20261202_0047_iteration_merge_policy](modules/20261202_0047_iteration_merge_policy.md)
93. [20261206_0048_model_cards](modules/20261206_0048_model_cards.md)
94. [20261206_0049_workspace_admin_grants](modules/20261206_0049_workspace_admin_grants.md)
95. [20261206_0050_admin_step_up](modules/20261206_0050_admin_step_up.md)
96. [20261206_0051_admin_key_usage](modules/20261206_0051_admin_key_usage.md)
97. [20261206_0052_supplier_accounts](modules/20261206_0052_supplier_accounts.md)
98. [20261206_0053_supplier_run_charges](modules/20261206_0053_supplier_run_charges.md)
99. [20261206_0054_supplier_model_settings](modules/20261206_0054_supplier_model_settings.md)
100. [20261206_0055_supplier_cost_limits](modules/20261206_0055_supplier_cost_limits.md)
101. [20261206_0056_iteration_model_targets](modules/20261206_0056_iteration_model_targets.md)
102. [20261208_0057_confirmed_privileged_scopes](modules/20261208_0057_confirmed_privileged_scopes.md)
103. [20261208_0058_profile_merge_tombstones](modules/20261208_0058_profile_merge_tombstones.md)
104. [20261209_0059_person_merge_approvals](modules/20261209_0059_person_merge_approvals.md)
105. [20261209_0060_task_approvals](modules/20261209_0060_task_approvals.md)
106. [20261210_0061_model_card_price_end](modules/20261210_0061_model_card_price_end.md)
107. [20261210_0062_model_catalog_archive](modules/20261210_0062_model_catalog_archive.md)
108. [20261210_0063_model_binding_archive](modules/20261210_0063_model_binding_archive.md)
109. [20261210_0064_agent_directory_archive](modules/20261210_0064_agent_directory_archive.md)
110. [20261211_0065_supplier_account_assignment](modules/20261211_0065_supplier_account_assignment.md)
111. [20261211_0066_pm_harnesses_and_project_owners](modules/20261211_0066_pm_harnesses_and_project_owners.md)
112. [20261211_0067_agent_team_display_names](modules/20261211_0067_agent_team_display_names.md)
113. [20261212_0068_operating_teams](modules/20261212_0068_operating_teams.md)
114. [20261212_0069_quota_coverage](modules/20261212_0069_quota_coverage.md)
115. [20261212_0070_task_model_choice](modules/20261212_0070_task_model_choice.md)
116. [20261215_0071_session_observation](modules/20261215_0071_session_observation.md)
117. [query_limits](modules/query_limits.md)
118. [refusal_next_steps](modules/refusal_next_steps.md)
119. [app_project_access](modules/app_project_access.md)
120. [revision_headers](modules/revision_headers.md)
121. [runtime_telemetry](modules/runtime_telemetry.md)
122. [database_runtime](modules/database_runtime.md)
123. [app_maintenance](modules/app_maintenance.md)
124. [mutation_versions](modules/mutation_versions.md)
125. [agent_skill_bundle](modules/agent_skill_bundle.md)
126. [schemas_autonomy](modules/schemas_autonomy.md)
127. [schemas_common](modules/schemas_common.md)
128. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
129. [schemas_delivery_evidence](modules/schemas_delivery_evidence.md)
130. [delivery_metrics](modules/delivery_metrics.md)
131. [schemas_execution_usage](modules/schemas_execution_usage.md)
132. [import_review](modules/import_review.md)
133. [schemas_intake](modules/schemas_intake.md)
134. [schemas_label](modules/schemas_label.md)
135. [schemas_maintenance](modules/schemas_maintenance.md)
136. [manual_provenance](modules/manual_provenance.md)
137. [schemas_network_access](modules/schemas_network_access.md)
138. [schemas_agent_connect](modules/schemas_agent_connect.md)
139. [schemas_operating_teams](modules/schemas_operating_teams.md)
140. [schemas_plan_share](modules/schemas_plan_share.md)
141. [planning_inputs](modules/planning_inputs.md)
142. [schemas_calendar](modules/schemas_calendar.md)
143. [schemas_pm](modules/schemas_pm.md)
144. [schemas_review_evidence](modules/schemas_review_evidence.md)
145. [schemas_saved_view](modules/schemas_saved_view.md)
146. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
147. [schemas_session](modules/schemas_session.md)
148. [snapshot](modules/snapshot.md)
149. [schemas_system_settings](modules/schemas_system_settings.md)
150. [schemas_email_settings](modules/schemas_email_settings.md)
151. [schemas_task_domain](modules/schemas_task_domain.md)
152. [merge_approval](modules/merge_approval.md)
153. [schemas_project_access](modules/schemas_project_access.md)
154. [agent_team_setup](modules/agent_team_setup.md)
155. [schemas_agent_planning](modules/schemas_agent_planning.md)
156. [schemas_supplier_quota](modules/schemas_supplier_quota.md)
157. [schemas_task_approval](modules/schemas_task_approval.md)
158. [schemas_task_model_choice](modules/schemas_task_model_choice.md)
159. [schemas_task_replacement](modules/schemas_task_replacement.md)
160. [task_routing](modules/task_routing.md)
161. [schemas_task_brief](modules/schemas_task_brief.md)
162. [schemas_llm](modules/schemas_llm.md)
163. [schemas_team](modules/schemas_team.md)
164. [schemas_template](modules/schemas_template.md)
165. [schemas_time_entry](modules/schemas_time_entry.md)
166. [time_report](modules/time_report.md)
167. [schemas_work_metrics](modules/schemas_work_metrics.md)
168. [schemas_iteration](modules/schemas_iteration.md)
169. [schemas_project](modules/schemas_project.md)
170. [schemas_release](modules/schemas_release.md)
171. [security](modules/security.md)
172. [server_features](modules/server_features.md)
173. [agent_routing_policy](modules/agent_routing_policy.md)
174. [agent_routing](modules/agent_routing.md)
175. [schemas_model_card](modules/schemas_model_card.md)
176. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
177. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
178. [agent_routing_rollout](modules/agent_routing_rollout.md)
179. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
180. [agent_team_credentials](modules/agent_team_credentials.md)
181. [bounded_scope_reads](modules/bounded_scope_reads.md)
182. [language_service](modules/language_service.md)
183. [model_identity](modules/model_identity.md)
184. [services_network_access](modules/services_network_access.md)
185. [routers_agent_connect](modules/routers_agent_connect.md)
186. [plan_checkpoints](modules/plan_checkpoints.md)
187. [planning_issues](modules/planning_issues.md)
188. [upgrade_service](modules/upgrade_service.md)
189. [upgrade](modules/upgrade.md)
190. [settings_read](modules/settings_read.md)
191. [sql_semantics](modules/sql_semantics.md)
192. [agent_rationale](modules/agent_rationale.md)
193. [command_reason](modules/command_reason.md)
194. [exceptions](modules/exceptions.md)
195. [github_links](modules/github_links.md)
196. [schemas_github](modules/schemas_github.md)
197. [not_found](modules/not_found.md)
198. [commands](modules/commands.md)
199. [import_review_service](modules/import_review_service.md)
200. [planning_input_context](modules/planning_input_context.md)
201. [public_origin](modules/public_origin.md)
202. [text_similarity](modules/text_similarity.md)
203. [time](modules/time.md)
204. [observability](modules/observability.md)
205. [app_database](modules/app_database.md)
206. [models_autonomy](modules/models_autonomy.md)
207. [models_calendar](modules/models_calendar.md)
208. [models_capacity](modules/models_capacity.md)
209. [models_database_migration](modules/models_database_migration.md)
210. [models_delivery_dependency](modules/models_delivery_dependency.md)
211. [models_discussion](modules/models_discussion.md)
212. [models_execution_usage](modules/models_execution_usage.md)
213. [models_external_link](modules/models_external_link.md)
214. [models_github](modules/models_github.md)
215. [models_identity](modules/models_identity.md)
216. [models_iteration](modules/models_iteration.md)
217. [models_label](modules/models_label.md)
218. [models_maintenance](modules/models_maintenance.md)
219. [native_connection](modules/native_connection.md)
220. [models_operating_teams](modules/models_operating_teams.md)
221. [models_outbound_webhook](modules/models_outbound_webhook.md)
222. [models_plan_share](modules/models_plan_share.md)
223. [models_pm](modules/models_pm.md)
224. [models_release](modules/models_release.md)
225. [models_project](modules/models_project.md)
226. [models_request_source](modules/models_request_source.md)
227. [models_routing_calibration](modules/models_routing_calibration.md)
228. [models_routing_qualification](modules/models_routing_qualification.md)
229. [models_runtime_observation](modules/models_runtime_observation.md)
230. [models_saved_view](modules/models_saved_view.md)
231. [models_supplier_quota](modules/models_supplier_quota.md)
232. [models_system_settings](modules/models_system_settings.md)
233. [models_task](modules/models_task.md)
234. [recovery](modules/recovery.md)
235. [models_task_approval](modules/models_task_approval.md)
236. [models_task_brief](modules/models_task_brief.md)
237. [task_merge_approval](modules/task_merge_approval.md)
238. [models_task_postponement](modules/models_task_postponement.md)
239. [models_task_replacement](modules/models_task_replacement.md)
240. [task_status_log](modules/task_status_log.md)
241. [team_member](modules/team_member.md)
242. [models_agent](modules/models_agent.md)
243. [delivery_observation](modules/delivery_observation.md)
244. [models_model_card](modules/models_model_card.md)
245. [task_acceptance](modules/task_acceptance.md)
246. [models_template](modules/models_template.md)
247. [models_time_entry](modules/models_time_entry.md)
248. [models_triage](modules/models_triage.md)
249. [user_session](modules/user_session.md)
250. [models___init__](modules/models___init__.md)
251. [catalog](modules/catalog.md)
252. [database_migration_canonical](modules/database_migration_canonical.md)
253. [source](modules/source.md)
254. [transfer](modules/transfer.md)
255. [cli_database_migration](modules/cli_database_migration.md)
256. [database_migration___init__](modules/database_migration___init__.md)
257. [migrations_env](modules/migrations_env.md)
258. [accepted_prerequisites](modules/accepted_prerequisites.md)
259. [admin_elevation](modules/admin_elevation.md)
260. [admin_key_usage](modules/admin_key_usage.md)
261. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
262. [calendar_rules](modules/calendar_rules.md)
263. [calendar_service](modules/calendar_service.md)
264. [calendars](modules/calendars.md)
265. [capacity_adjustments](modules/capacity_adjustments.md)
266. [capacity_service](modules/capacity_service.md)
267. [routers_capacity](modules/routers_capacity.md)
268. [delivery_dependency_service](modules/delivery_dependency_service.md)
269. [delivery_merge_gate](modules/delivery_merge_gate.md)
270. [delivery_metrics_service](modules/delivery_metrics_service.md)
271. [dependency_order](modules/dependency_order.md)
272. [discussion_service](modules/discussion_service.md)
273. [execution_planning_window](modules/execution_planning_window.md)
274. [agent_deletion](modules/agent_deletion.md)
275. [allocation_removal](modules/allocation_removal.md)
276. [identity_service](modules/identity_service.md)
277. [import_planning_service](modules/import_planning_service.md)
278. [iteration_date_move](modules/iteration_date_move.md)
279. [iteration_service](modules/iteration_service.md)
280. [iterations](modules/iterations.md)
281. [label_service](modules/label_service.md)
282. [labels](modules/labels.md)
283. [live_attempt](modules/live_attempt.md)
284. [manual_provenance_service](modules/manual_provenance_service.md)
285. [merge_approval_service](modules/merge_approval_service.md)
286. [model_binding_cleanup](modules/model_binding_cleanup.md)
287. [model_catalog_cleanup](modules/model_catalog_cleanup.md)
288. [native_session_service](modules/native_session_service.md)
289. [owner_acceptance](modules/owner_acceptance.md)
290. [pm_harness_service](modules/pm_harness_service.md)
291. [pm_ownership_service](modules/pm_ownership_service.md)
292. [profile_merge_service](modules/profile_merge_service.md)
293. [release_deployment_service](modules/release_deployment_service.md)
294. [saved_view_service](modules/saved_view_service.md)
295. [scheduling_rules_service](modules/scheduling_rules_service.md)
296. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
297. [session_service](modules/session_service.md)
298. [http_authority](modules/http_authority.md)
299. [routers_identity](modules/routers_identity.md)
300. [saved_views](modules/saved_views.md)
301. [routers_session](modules/routers_session.md)
302. [services_operating_teams](modules/services_operating_teams.md)
303. [routers_operating_teams](modules/routers_operating_teams.md)
304. [task_approval_service](modules/task_approval_service.md)
305. [task_context_revision_service](modules/task_context_revision_service.md)
306. [task_display_state](modules/task_display_state.md)
307. [task_hierarchy_service](modules/task_hierarchy_service.md)
308. [task_postponement_service](modules/task_postponement_service.md)
309. [task_reactivation_service](modules/task_reactivation_service.md)
310. [task_recovery_service](modules/task_recovery_service.md)
311. [task_review_projection](modules/task_review_projection.md)
312. [task_brief_service](modules/task_brief_service.md)
313. [task_domain_service](modules/task_domain_service.md)
314. [task_replacement_service](modules/task_replacement_service.md)
315. [task_root_blocker_service](modules/task_root_blocker_service.md)
316. [task_routing_service](modules/task_routing_service.md)
317. [task_timeline_service](modules/task_timeline_service.md)
318. [team_eligibility](modules/team_eligibility.md)
319. [team_service](modules/team_service.md)
320. [routers_team](modules/routers_team.md)
321. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
322. [snapshot_service](modules/snapshot_service.md)
323. [plan_share_service](modules/plan_share_service.md)
324. [plan_shares](modules/plan_shares.md)
325. [template_service](modules/template_service.md)
326. [templates](modules/templates.md)
327. [time_entry_service](modules/time_entry_service.md)
328. [time_report_service](modules/time_report_service.md)
329. [services_work_metrics](modules/services_work_metrics.md)
330. [capacity_transfers](modules/capacity_transfers.md)
331. [import_parser](modules/import_parser.md)
332. [url_policy](modules/url_policy.md)
333. [schemas_external_link](modules/schemas_external_link.md)
334. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
335. [schemas_request_source](modules/schemas_request_source.md)
336. [review_provenance](modules/review_provenance.md)
337. [system_settings_service](modules/system_settings_service.md)
338. [routers_system_settings](modules/routers_system_settings.md)
339. [email_settings_service](modules/email_settings_service.md)
340. [routers_email_settings](modules/routers_email_settings.md)
341. [notification_service](modules/notification_service.md)
342. [outbound_webhook_service](modules/outbound_webhook_service.md)
343. [worker](modules/worker.md)
344. [outbound_webhooks](modules/outbound_webhooks.md)
345. [external_link_service](modules/external_link_service.md)
346. [github_status_service](modules/github_status_service.md)
347. [github_reconciliation_service](modules/github_reconciliation_service.md)
348. [services_delivery_evidence](modules/services_delivery_evidence.md)
349. [request_source_service](modules/request_source_service.md)
350. [request_sources](modules/request_sources.md)
351. [project_service](modules/project_service.md)
352. [task_status_service](modules/task_status_service.md)
353. [team_transition](modules/team_transition.md)
354. [source_link_policy](modules/source_link_policy.md)
355. [schemas_task](modules/schemas_task.md)
356. [schemas_gantt](modules/schemas_gantt.md)
357. [schemas_task_postponement](modules/schemas_task_postponement.md)
358. [task_detail](modules/task_detail.md)
359. [schemas_triage](modules/schemas_triage.md)
360. [schemas___init__](modules/schemas___init__.md)
361. [schemas_agent](modules/schemas_agent.md)
362. [agent_run_read](modules/agent_run_read.md)
363. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
364. [agent_readiness](modules/agent_readiness.md)
365. [agent_definition_gaps](modules/agent_definition_gaps.md)
366. [llm_service](modules/llm_service.md)
367. [pipeline_filters](modules/pipeline_filters.md)
368. [retained_work](modules/retained_work.md)
369. [runtime_observation_service](modules/runtime_observation_service.md)
370. [task_detail_service](modules/task_detail_service.md)
371. [task_import_service](modules/task_import_service.md)
372. [task_service](modules/task_service.md)
373. [export](modules/export.md)
374. [snapshots](modules/snapshots.md)
375. [agent_routing_observability](modules/agent_routing_observability.md)
376. [agent_service](modules/agent_service.md)
377. [iteration_publish](modules/iteration_publish.md)
378. [iteration_dispatch](modules/iteration_dispatch.md)
379. [iteration_release](modules/iteration_release.md)
380. [iteration_review](modules/iteration_review.md)
381. [iteration_supervisor](modules/iteration_supervisor.md)
382. [iteration_advisory](modules/iteration_advisory.md)
383. [agent_skill_bundles](modules/agent_skill_bundles.md)
384. [agent_dispatchability](modules/agent_dispatchability.md)
385. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
386. [agent_routing_service](modules/agent_routing_service.md)
387. [agent_team_setup_service](modules/agent_team_setup_service.md)
388. [demo_workspace](modules/demo_workspace.md)
389. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
390. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
391. [execution_reconciliation](modules/execution_reconciliation.md)
392. [execution_usage_service](modules/execution_usage_service.md)
393. [agent_run_read_service](modules/agent_run_read_service.md)
394. [github_status_automation_service](modules/github_status_automation_service.md)
395. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
396. [maintenance_window_service](modules/maintenance_window_service.md)
397. [maintenance_windows](modules/maintenance_windows.md)
398. [model_card_service](modules/model_card_service.md)
399. [pipeline_read_service](modules/pipeline_read_service.md)
400. [release_service](modules/release_service.md)
401. [projects](modules/projects.md)
402. [project_github_repository_service](modules/project_github_repository_service.md)
403. [services_review_evidence](modules/services_review_evidence.md)
404. [review_workload](modules/review_workload.md)
405. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
406. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
407. [scheduler_service](modules/scheduler_service.md)
408. [routers_gantt](modules/routers_gantt.md)
409. [routers_llm](modules/routers_llm.md)
410. [agent_planning_service](modules/agent_planning_service.md)
411. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
412. [retained_planning_output](modules/retained_planning_output.md)
413. [supplier_quota_service](modules/supplier_quota_service.md)
414. [iteration_coordinator](modules/iteration_coordinator.md)
415. [iteration_delivery](modules/iteration_delivery.md)
416. [iteration_limits](modules/iteration_limits.md)
417. [iteration_queue](modules/iteration_queue.md)
418. [subscription_sources](modules/subscription_sources.md)
419. [quota_coverage](modules/quota_coverage.md)
420. [quota_review](modules/quota_review.md)
421. [subscription_learning](modules/subscription_learning.md)
422. [supplier_capacity_service](modules/supplier_capacity_service.md)
423. [quota_planning](modules/quota_planning.md)
424. [supplier_limit_service](modules/supplier_limit_service.md)
425. [reviewer_feasibility](modules/reviewer_feasibility.md)
426. [supplier_run_service](modules/supplier_run_service.md)
427. [services_task_model_choice](modules/services_task_model_choice.md)
428. [routers_task_domain](modules/routers_task_domain.md)
429. [delivery_dependencies](modules/delivery_dependencies.md)
430. [routers_discussion](modules/routers_discussion.md)
431. [time_entries](modules/time_entries.md)
432. [triage_service](modules/triage_service.md)
433. [routers_triage](modules/routers_triage.md)
434. [agent_work_service](modules/agent_work_service.md)
435. [mcp_agent_tools](modules/mcp_agent_tools.md)
436. [mcp_server](modules/mcp_server.md)
437. [routers_agent](modules/routers_agent.md)
438. [routers_agent_planning](modules/routers_agent_planning.md)
439. [agent_catalog](modules/agent_catalog.md)
440. [supplier_accounts](modules/supplier_accounts.md)
441. [github_webhook_service](modules/github_webhook_service.md)
442. [routers_github](modules/routers_github.md)
443. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
444. [tasks](modules/tasks.md)
445. [team_cleanup](modules/team_cleanup.md)
446. [web_intake_service](modules/web_intake_service.md)
447. [routers_intake](modules/routers_intake.md)
448. [app_main](modules/app_main.md)
449. [routers___init__](modules/routers___init__.md)
450. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
451. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
452. [test_server_acceptance](modules/test_server_acceptance.md)
453. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
454. [test_work_package_service](modules/test_work_package_service.md)
455. [test_database_configuration](modules/test_database_configuration.md)
456. [test_deployment_topology](modules/test_deployment_topology.md)
457. [test_observability](modules/test_observability.md)
458. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
459. [test_postgresql_usage](modules/test_postgresql_usage.md)
460. [test_query_boundaries](modules/test_query_boundaries.md)
461. [test_runtime_policy](modules/test_runtime_policy.md)
462. [test_schema_behavior](modules/test_schema_behavior.md)
463. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
464. [test_cutover_evidence](modules/test_cutover_evidence.md)
465. [test_documentation_boundary](modules/test_documentation_boundary.md)
466. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
467. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
468. [test_source_preflight](modules/test_source_preflight.md)
469. [test_transfer_catalog](modules/test_transfer_catalog.md)
470. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
471. [0001_wave0_probe](modules/0001_wave0_probe.md)
472. [test_admin_key_usage_migration](modules/test_admin_key_usage_migration.md)
473. [test_admin_step_up_migration](modules/test_admin_step_up_migration.md)
474. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
475. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
476. [test_initial_schema](modules/test_initial_schema.md)
477. [test_migration_chain_order](modules/test_migration_chain_order.md)
478. [test_migration_logging](modules/test_migration_logging.md)
479. [test_model_archive_migration](modules/test_model_archive_migration.md)
480. [test_model_cards_migration](modules/test_model_cards_migration.md)
481. [test_person_merge_approval_migration](modules/test_person_merge_approval_migration.md)
482. [test_profile_merge_tombstone_migration](modules/test_profile_merge_tombstone_migration.md)
483. [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md)
484. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
485. [test_release_deployment_migration](modules/test_release_deployment_migration.md)
486. [test_release_move_archive_migration](modules/test_release_move_archive_migration.md)
487. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
488. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
489. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
490. [test_run_harness_session_migration](modules/test_run_harness_session_migration.md)
491. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
492. [test_task_approvals_migration](modules/test_task_approvals_migration.md)
493. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
494. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
495. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
496. [test_workspace_admin_grant_migration](modules/test_workspace_admin_grant_migration.md)
497. [test_android_cleanup](modules/test_android_cleanup.md)
498. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
499. [test_load_tooling](modules/test_load_tooling.md)
500. [test_local_baseline](modules/test_local_baseline.md)
501. [test_routing_evidence](modules/test_routing_evidence.md)
502. [app_reads](modules/app_reads.md)
503. [support_authority](modules/support_authority.md)
504. [both_databases](modules/both_databases.md)
505. [support_database](modules/support_database.md)
506. [database_shards](modules/database_shards.md)
507. [delivery](modules/delivery.md)
508. [delivery_target](modules/delivery_target.md)
509. [factories](modules/factories.md)
510. [faults](modules/faults.md)
511. [host_names](modules/host_names.md)
512. [advisory](modules/advisory.md)
513. [iteration_cli_child](modules/iteration_cli_child.md)
514. [legacy_iteration](modules/legacy_iteration.md)
515. [test_allocation_identity](modules/test_allocation_identity.md)
516. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
517. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
518. [test_profile_identity](modules/test_profile_identity.md)
519. [merge](modules/merge.md)
520. [preloaded_cli](modules/preloaded_cli.md)
521. [quota_check_child](modules/quota_check_child.md)
522. [quota_capture_child](modules/quota_capture_child.md)
523. [routes](modules/routes.md)
524. [runtime_peer](modules/runtime_peer.md)
525. [schema](modules/schema.md)
526. [support___init__](modules/support___init__.md)
527. [conftest](modules/conftest.md)
528. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
529. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
530. [test_project_identity](modules/test_project_identity.md)
531. [test_project_identity_scope](modules/test_project_identity_scope.md)
532. [test_populated_history_migration](modules/test_populated_history_migration.md)
533. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
534. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
535. [transactions](modules/transactions.md)
536. [unusable_input](modules/unusable_input.md)
537. [wait_world](modules/wait_world.md)
538. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
539. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
540. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
541. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
542. [test_agent_routing_data](modules/test_agent_routing_data.md)
543. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
544. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
545. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
546. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
547. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
548. [test_agent_routing_service](modules/test_agent_routing_service.md)
549. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
550. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
551. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
552. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
553. [test_agent_skill_validation_modes](modules/test_agent_skill_validation_modes.md)
554. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
555. [test_agent_team_contract_scripts](modules/test_agent_team_contract_scripts.md)
556. [test_agent_team_manifest_codes](modules/test_agent_team_manifest_codes.md)
557. [test_agent_team_refusal_codes](modules/test_agent_team_refusal_codes.md)
558. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
559. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
560. [test_authority_migrations](modules/test_authority_migrations.md)
561. [test_backend_lock_files](modules/test_backend_lock_files.md)
562. [test_capacity_contract](modules/test_capacity_contract.md)
563. [test_catalog_read_scope](modules/test_catalog_read_scope.md)
564. [test_client_address_forwarding](modules/test_client_address_forwarding.md)
565. [test_client_contract](modules/test_client_contract.md)
566. [test_compose_settings_coverage](modules/test_compose_settings_coverage.md)
567. [test_database_harness](modules/test_database_harness.md)
568. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
569. [test_agent_run_start_time](modules/test_agent_run_start_time.md)
570. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
571. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
572. [test_agent_team_setup](modules/test_agent_team_setup.md)
573. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
574. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
575. [test_agent_rationale_replay](modules/test_agent_rationale_replay.md)
576. [test_agent_rationale](modules/test_agent_rationale.md)
577. [test_agent_rationale_scripts](modules/test_agent_rationale_scripts.md)
578. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
579. [test_analytics_scopes](modules/test_analytics_scopes.md)
580. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
581. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
582. [test_demo_workspace](modules/test_demo_workspace.md)
583. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
584. [test_deployment_configuration](modules/test_deployment_configuration.md)
585. [test_deployment_record](modules/test_deployment_record.md)
586. [test_discovery_routes](modules/test_discovery_routes.md)
587. [test_effective_deferral](modules/test_effective_deferral.md)
588. [test_execution_usage](modules/test_execution_usage.md)
589. [test_execution_working_dates](modules/test_execution_working_dates.md)
590. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
591. [test_github_reconciliation](modules/test_github_reconciliation.md)
592. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
593. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
594. [test_github_release_publication](modules/test_github_release_publication.md)
595. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
596. [test_intake_source_link](modules/test_intake_source_link.md)
597. [test_iteration_advisory](modules/test_iteration_advisory.md)
598. [test_iteration_hooks](modules/test_iteration_hooks.md)
599. [test_iteration_journal_texts](modules/test_iteration_journal_texts.md)
600. [test_iteration_limits](modules/test_iteration_limits.md)
601. [test_iteration_profiles](modules/test_iteration_profiles.md)
602. [test_iteration_publish](modules/test_iteration_publish.md)
603. [test_iteration_release](modules/test_iteration_release.md)
604. [test_iteration_release_target](modules/test_iteration_release_target.md)
605. [test_iteration_delivery](modules/test_iteration_delivery.md)
606. [test_iteration_delivery_argv](modules/test_iteration_delivery_argv.md)
607. [test_iteration_delivery_releases](modules/test_iteration_delivery_releases.md)
608. [test_iteration_review](modules/test_iteration_review.md)
609. [test_iteration_advisory_server](modules/test_iteration_advisory_server.md)
610. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
611. [test_iteration_supervisor_prerequisites](modules/test_iteration_supervisor_prerequisites.md)
612. [test_iteration_wake](modules/test_iteration_wake.md)
613. [test_iteration_watch](modules/test_iteration_watch.md)
614. [test_lan_gateway_configuration](modules/test_lan_gateway_configuration.md)
615. [test_llm_service](modules/test_llm_service.md)
616. [test_managed_authority](modules/test_managed_authority.md)
617. [test_admin_step_up](modules/test_admin_step_up.md)
618. [test_agent_admin_session](modules/test_agent_admin_session.md)
619. [test_agent_person_profile_links](modules/test_agent_person_profile_links.md)
620. [test_agent_project_access_notice](modules/test_agent_project_access_notice.md)
621. [test_agent_project_role_grants](modules/test_agent_project_role_grants.md)
622. [test_agent_team_removal](modules/test_agent_team_removal.md)
623. [test_agent_team_runtime_identity_settle](modules/test_agent_team_runtime_identity_settle.md)
624. [test_allocation_recovery](modules/test_allocation_recovery.md)
625. [test_assignment_paging](modules/test_assignment_paging.md)
626. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
627. [test_closed_acceptance_record](modules/test_closed_acceptance_record.md)
628. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
629. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
630. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
631. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
632. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
633. [test_metric_matches](modules/test_metric_matches.md)
634. [test_mobile_contract](modules/test_mobile_contract.md)
635. [test_model_card_explorer_converter](modules/test_model_card_explorer_converter.md)
636. [test_model_cards](modules/test_model_cards.md)
637. [test_model_cards_rules](modules/test_model_cards_rules.md)
638. [test_model_catalog_cleanup](modules/test_model_catalog_cleanup.md)
639. [test_agent_deletion](modules/test_agent_deletion.md)
640. [test_model_binding_cleanup](modules/test_model_binding_cleanup.md)
641. [test_model_command_audit](modules/test_model_command_audit.md)
642. [test_mutation_versions](modules/test_mutation_versions.md)
643. [test_native_connections](modules/test_native_connections.md)
644. [test_network_access](modules/test_network_access.md)
645. [test_not_found_error](modules/test_not_found_error.md)
646. [test_observer_sessions](modules/test_observer_sessions.md)
647. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
648. [test_agent_admin_read](modules/test_agent_admin_read.md)
649. [test_agent_admin_read_mcp](modules/test_agent_admin_read_mcp.md)
650. [test_agent_route_permission_matrix](modules/test_agent_route_permission_matrix.md)
651. [test_agent_write_route_authority](modules/test_agent_write_route_authority.md)
652. [test_operating_teams](modules/test_operating_teams.md)
653. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
654. [test_command_reason_header](modules/test_command_reason_header.md)
655. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
656. [test_person_run_reads](modules/test_person_run_reads.md)
657. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
658. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
659. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
660. [test_plan_shares](modules/test_plan_shares.md)
661. [test_planning_input_context](modules/test_planning_input_context.md)
662. [test_planning_issues](modules/test_planning_issues.md)
663. [test_pm_agent_execution_refusal](modules/test_pm_agent_execution_refusal.md)
664. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
665. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
666. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
667. [test_process_roles](modules/test_process_roles.md)
668. [test_profile_capacity](modules/test_profile_capacity.md)
669. [test_agent_definition_gaps](modules/test_agent_definition_gaps.md)
670. [test_agent_dispatchability](modules/test_agent_dispatchability.md)
671. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
672. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
673. [test_profile_merge](modules/test_profile_merge.md)
674. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
675. [test_project_review_policy](modules/test_project_review_policy.md)
676. [test_project_working_timezone](modules/test_project_working_timezone.md)
677. [test_projectless_agent_writes](modules/test_projectless_agent_writes.md)
678. [test_proxy_query_logs](modules/test_proxy_query_logs.md)
679. [test_proxy_reason_headers](modules/test_proxy_reason_headers.md)
680. [test_public_origin](modules/test_public_origin.md)
681. [test_quota_planning](modules/test_quota_planning.md)
682. [test_readiness_detail](modules/test_readiness_detail.md)
683. [test_readiness_stage](modules/test_readiness_stage.md)
684. [test_record_release_deployment](modules/test_record_release_deployment.md)
685. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
686. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
687. [test_release_deployments](modules/test_release_deployments.md)
688. [test_release_move_archive](modules/test_release_move_archive.md)
689. [test_retained_estimate_revalidation](modules/test_retained_estimate_revalidation.md)
690. [test_quota_drift_projection](modules/test_quota_drift_projection.md)
691. [test_review_harness_sessions](modules/test_review_harness_sessions.md)
692. [test_reviewer_preflight_runner](modules/test_reviewer_preflight_runner.md)
693. [test_role_guidance_walkthrough](modules/test_role_guidance_walkthrough.md)
694. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
695. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
696. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
697. [test_run_harness_sessions](modules/test_run_harness_sessions.md)
698. [test_runner_lifecycle](modules/test_runner_lifecycle.md)
699. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
700. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
701. [test_runtime_observations](modules/test_runtime_observations.md)
702. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
703. [test_saved_view_service](modules/test_saved_view_service.md)
704. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
705. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
706. [test_iteration_dispatch_merge_prerequisites](modules/test_iteration_dispatch_merge_prerequisites.md)
707. [test_maintenance_window](modules/test_maintenance_window.md)
708. [test_schedule_refusal_explanation](modules/test_schedule_refusal_explanation.md)
709. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
710. [test_row_occupied_days](modules/test_row_occupied_days.md)
711. [test_row_occupied_days_quota](modules/test_row_occupied_days_quota.md)
712. [test_schedule_preview_allocation](modules/test_schedule_preview_allocation.md)
713. [test_schedule_working_date](modules/test_schedule_working_date.md)
714. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
715. [test_scheduling_rules_storage](modules/test_scheduling_rules_storage.md)
716. [test_server_features](modules/test_server_features.md)
717. [test_session_limit_dispatch](modules/test_session_limit_dispatch.md)
718. [test_settings_read_access](modules/test_settings_read_access.md)
719. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
720. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
721. [test_start_on_accepted_prerequisite](modules/test_start_on_accepted_prerequisite.md)
722. [test_review_refusal_causes](modules/test_review_refusal_causes.md)
723. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
724. [test_subscription_course](modules/test_subscription_course.md)
725. [test_subscription_learning](modules/test_subscription_learning.md)
726. [test_subscription_sources](modules/test_subscription_sources.md)
727. [test_supplier_quota](modules/test_supplier_quota.md)
728. [quota_world](modules/quota_world.md)
729. [test_mcp_quota_card_tools](modules/test_mcp_quota_card_tools.md)
730. [test_supplier_cost_limits](modules/test_supplier_cost_limits.md)
731. [test_supplier_run_charges](modules/test_supplier_run_charges.md)
732. [test_quota_coverage](modules/test_quota_coverage.md)
733. [test_supplier_capacity](modules/test_supplier_capacity.md)
734. [test_quota_observation](modules/test_quota_observation.md)
735. [test_quota_lost_report](modules/test_quota_lost_report.md)
736. [test_quota_check_journal](modules/test_quota_check_journal.md)
737. [test_quota_renewal](modules/test_quota_renewal.md)
738. [test_quota_window_end](modules/test_quota_window_end.md)
739. [test_support_authority](modules/test_support_authority.md)
740. [test_support_routes](modules/test_support_routes.md)
741. [test_task_approvals](modules/test_task_approvals.md)
742. [test_task_domain](modules/test_task_domain.md)
743. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
744. [test_delivery_metrics](modules/test_delivery_metrics.md)
745. [test_human_work_queries](modules/test_human_work_queries.md)
746. [test_pm_agent_reopen](modules/test_pm_agent_reopen.md)
747. [test_task_discussion](modules/test_task_discussion.md)
748. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
749. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
750. [test_task_pagination](modules/test_task_pagination.md)
751. [test_task_postponement](modules/test_task_postponement.md)
752. [test_planning_read_models](modules/test_planning_read_models.md)
753. [test_task_reactivation](modules/test_task_reactivation.md)
754. [test_task_root_blocker](modules/test_task_root_blocker.md)
755. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
756. [test_task_model_choice](modules/test_task_model_choice.md)
757. [test_task_supersession](modules/test_task_supersession.md)
758. [test_task_update_scheduler_dates](modules/test_task_update_scheduler_dates.md)
759. [test_team_directory_cleanup](modules/test_team_directory_cleanup.md)
760. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
761. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
762. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
763. [test_pm_harnesses_and_ownership](modules/test_pm_harnesses_and_ownership.md)
764. [test_review_provenance](modules/test_review_provenance.md)
765. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
766. [test_capacity_transfers](modules/test_capacity_transfers.md)
767. [test_current_workload_transport](modules/test_current_workload_transport.md)
768. [test_iteration_date_move](modules/test_iteration_date_move.md)
769. [test_iteration_closure](modules/test_iteration_closure.md)
770. [test_publish_over_existing_commitment](modules/test_publish_over_existing_commitment.md)
771. [test_rebaseline_reason_preview](modules/test_rebaseline_reason_preview.md)
772. [test_reviewer_feasibility](modules/test_reviewer_feasibility.md)
773. [test_iteration_coordinator](modules/test_iteration_coordinator.md)
774. [test_iteration_wake_decisions](modules/test_iteration_wake_decisions.md)
775. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
776. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
777. [test_routing_preview_size](modules/test_routing_preview_size.md)
778. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
779. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
780. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
781. [test_pipeline_row_cap](modules/test_pipeline_row_cap.md)
782. [test_release_disconnected_work](modules/test_release_disconnected_work.md)
783. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
784. [test_delivery_merge_gate](modules/test_delivery_merge_gate.md)
785. [test_delivery_evidence](modules/test_delivery_evidence.md)
786. [test_execution_planning_window](modules/test_execution_planning_window.md)
787. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
788. [test_held_acceptance](modules/test_held_acceptance.md)
789. [test_delivery_commit_identity](modules/test_delivery_commit_identity.md)
790. [test_iteration_wake_server](modules/test_iteration_wake_server.md)
791. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
792. [test_github_reads_configuration](modules/test_github_reads_configuration.md)
793. [test_manual_review_findings](modules/test_manual_review_findings.md)
794. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
795. [test_owner_accepts_own_work](modules/test_owner_accepts_own_work.md)
796. [test_own_work_history](modules/test_own_work_history.md)
797. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
798. [test_live_attempt_updates](modules/test_live_attempt_updates.md)
799. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
800. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
801. [test_release_review_verdicts](modules/test_release_review_verdicts.md)
802. [test_session_limit_end](modules/test_session_limit_end.md)
803. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
804. [test_strict_delivery_evidence](modules/test_strict_delivery_evidence.md)
805. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
806. [test_task_replacement](modules/test_task_replacement.md)
807. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
808. [test_team_revision_headers](modules/test_team_revision_headers.md)
809. [test_team_topology_read](modules/test_team_topology_read.md)
810. [test_terminal_task_states](modules/test_terminal_task_states.md)
811. [test_time_entries](modules/test_time_entries.md)
812. [test_time_reports](modules/test_time_reports.md)
813. [test_triage_label_filter](modules/test_triage_label_filter.md)
814. [test_triage_required_fields](modules/test_triage_required_fields.md)
815. [test_trusted_local_agent_authority](modules/test_trusted_local_agent_authority.md)
816. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
817. [test_unused_allocation](modules/test_unused_allocation.md)
818. [test_verification_preview_history](modules/test_verification_preview_history.md)
819. [test_verifier_presence](modules/test_verifier_presence.md)
820. [test_work_correctness](modules/test_work_correctness.md)
821. [test_work_delivery_links](modules/test_work_delivery_links.md)
822. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
823. [test_workspace_admin_authority](modules/test_workspace_admin_authority.md)
824. [test_admin_key_break_glass](modules/test_admin_key_break_glass.md)
825. [test_principal_roles_listing](modules/test_principal_roles_listing.md)
826. [role_lifecycle_example](modules/role_lifecycle_example.md)
827. [single-page-toolbar](modules/single-page-toolbar.md)
828. [eslint.config](modules/eslint.config.md)
829. [check-bundle-budget](modules/check-bundle-budget.md)
830. [check-query-feedback](modules/check-query-feedback.md)
831. [check-query-feedback.test](modules/check-query-feedback.test.md)
832. [check-tailwind-classes](modules/check-tailwind-classes.md)
833. [check-task-selection-layout](modules/check-task-selection-layout.md)
834. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
835. [find-unused-exports](modules/find-unused-exports.md)
836. [start-demo-server](modules/start-demo-server.md)
837. [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md)
838. [quotaPlanning](modules/quotaPlanning.md)
839. [Checkbox](modules/Checkbox.md)
840. [CollapsibleSection](modules/CollapsibleSection.md)
841. [DisabledReason](modules/DisabledReason.md)
842. [DisabledControl](modules/DisabledControl.md)
843. [Input](modules/Input.md)
844. [Input.test](modules/Input.test.md)
845. [Select](modules/Select.md)
846. [TechnicalDetails](modules/TechnicalDetails.md)
847. [Textarea](modules/Textarea.md)
848. [buttonStyles](modules/buttonStyles.md)
849. [Button](modules/Button.md)
850. [Button.test](modules/Button.test.md)
851. [ButtonLink](modules/ButtonLink.md)
852. [ButtonLink.test](modules/ButtonLink.test.md)
853. [dialogLayer](modules/dialogLayer.md)
854. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
855. [formControlLabels.test](modules/formControlLabels.test.md)
856. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
857. [leaveGuardBypass](modules/leaveGuardBypass.md)
858. [LiveWindowStatus](modules/LiveWindowStatus.md)
859. [WorkFreshness](modules/WorkFreshness.md)
860. [toast](modules/toast.md)
861. [ToastProvider](modules/ToastProvider.md)
862. [ToastProvider.test](modules/ToastProvider.test.md)
863. [unscheduledReason](modules/unscheduledReason.md)
864. [UnscheduledTasks](modules/UnscheduledTasks.md)
865. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
866. [LabelChip](modules/LabelChip.md)
867. [labelLookups](modules/labelLookups.md)
868. [BrandMark](modules/BrandMark.md)
869. [ScopePicker](modules/ScopePicker.md)
870. [commandMenuEvents](modules/commandMenuEvents.md)
871. [setupGuideEvents](modules/setupGuideEvents.md)
872. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
873. [projectPortfolio](modules/projectPortfolio.md)
874. [AccessKeysSummary](modules/AccessKeysSummary.md)
875. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
876. [ConstraintsPanel](modules/ConstraintsPanel.md)
877. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
878. [WithheldValuesNote](modules/WithheldValuesNote.md)
879. [protectedQueryKeys](modules/protectedQueryKeys.md)
880. [settingsFieldLabels](modules/settingsFieldLabels.md)
881. [sharedUnlock](modules/sharedUnlock.md)
882. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
883. [AssigneeSelect](modules/AssigneeSelect.md)
884. [claimTime](modules/claimTime.md)
885. [SortableTaskItem](modules/SortableTaskItem.md)
886. [TaskCreateSections](modules/TaskCreateSections.md)
887. [TaskViewOptions](modules/TaskViewOptions.md)
888. [closedAcceptance](modules/closedAcceptance.md)
889. [AcceptedCriteria](modules/AcceptedCriteria.md)
890. [taskDraftStorage](modules/taskDraftStorage.md)
891. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
892. [taskRowValues](modules/taskRowValues.md)
893. [taskViewSession](modules/taskViewSession.md)
894. [useDraftDismissal](modules/useDraftDismissal.md)
895. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
896. [useNarrowTaskRows](modules/useNarrowTaskRows.md)
897. [useTaskSelection](modules/useTaskSelection.md)
898. [AgentQuotaSourceFields](modules/AgentQuotaSourceFields.md)
899. [ConnectionState](modules/ConnectionState.md)
900. [ServerCodes](modules/ServerCodes.md)
901. [auditedChange](modules/auditedChange.md)
902. [modelCardsModel](modules/modelCardsModel.md)
903. [quotaCoverageModel](modules/quotaCoverageModel.md)
904. [roleAssignmentModes](modules/roleAssignmentModes.md)
905. [triageViewDraft](modules/triageViewDraft.md)
906. [useFocusAfterRender](modules/useFocusAfterRender.md)
907. [useViewAddress](modules/useViewAddress.md)
908. [FilterBar](modules/FilterBar.md)
909. [InlineEmptyState](modules/InlineEmptyState.md)
910. [MasterProgress](modules/MasterProgress.md)
911. [MasterProgress.test](modules/MasterProgress.test.md)
912. [OverflowMenu](modules/OverflowMenu.md)
913. [PageLayout](modules/PageLayout.md)
914. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
915. [PageToolbar](modules/PageToolbar.md)
916. [PageToolbar.test](modules/PageToolbar.test.md)
917. [SectionCard](modules/SectionCard.md)
918. [SegmentedControl](modules/SegmentedControl.md)
919. [Select.test](modules/Select.test.md)
920. [StickyRail](modules/StickyRail.md)
921. [ViewSwitch](modules/ViewSwitch.md)
922. [index](modules/index.md)
923. [tone](modules/tone.md)
924. [projectStatusStyles](modules/projectStatusStyles.md)
925. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
926. [Pill](modules/Pill.md)
927. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
928. [tone.test](modules/tone.test.md)
929. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
930. [connectAgent](modules/connectAgent.md)
931. [directoryModel](modules/directoryModel.md)
932. [connectAgent.test](modules/connectAgent.test.md)
933. [manifestCodes](modules/manifestCodes.md)
934. [manifestLocations](modules/manifestLocations.md)
935. [manifestLocations.test](modules/manifestLocations.test.md)
936. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
937. [AgentTeamStepList](modules/AgentTeamStepList.md)
938. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
939. [requestFailure](modules/requestFailure.md)
940. [runtimeOfMember.test](modules/runtimeOfMember.test.md)
941. [statusScopes](modules/statusScopes.md)
942. [statusScopes.test](modules/statusScopes.test.md)
943. [firstRunSteps](modules/firstRunSteps.md)
944. [getStartedVisibility](modules/getStartedVisibility.md)
945. [sampleProject.fixture](modules/sampleProject.fixture.md)
946. [sampleProjectStore](modules/sampleProjectStore.md)
947. [setupReturn](modules/setupReturn.md)
948. [ElevationComplete](modules/ElevationComplete.md)
949. [accountMenuRow](modules/accountMenuRow.md)
950. [adminState](modules/adminState.md)
951. [identityContext](modules/identityContext.md)
952. [IdentityBanners](modules/IdentityBanners.md)
953. [adminUnlockPath](modules/adminUnlockPath.md)
954. [useProjectEditAccess](modules/useProjectEditAccess.md)
955. [useReadOnly](modules/useReadOnly.md)
956. [mutationFeedback](modules/mutationFeedback.md)
957. [overviewTaskThread](modules/overviewTaskThread.md)
958. [planningMasters_masters](modules/planningMasters_masters.md)
959. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
960. [planningReturn](modules/planningReturn.md)
961. [planCheckpoints](modules/planCheckpoints.md)
962. [planningTaskIssues](modules/planningTaskIssues.md)
963. [atRiskReasons](modules/atRiskReasons.md)
964. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
965. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
966. [scheduleCapacityIssues](modules/scheduleCapacityIssues.md)
967. [scheduleApply](modules/scheduleApply.md)
968. [scheduleApply.test](modules/scheduleApply.test.md)
969. [scheduleCapacityIssues.test](modules/scheduleCapacityIssues.test.md)
970. [scheduleEvidence](modules/scheduleEvidence.md)
971. [useIterationPanels](modules/useIterationPanels.md)
972. [frontend_src_features_quotaReading](modules/frontend_src_features_quotaReading.md)
973. [quotaAdminModel](modules/quotaAdminModel.md)
974. [scopeStore](modules/scopeStore.md)
975. [taskTransitions](modules/taskTransitions.md)
976. [taskTransitions.test](modules/taskTransitions.test.md)
977. [useLiveWindow](modules/useLiveWindow.md)
978. [workQueryFreshness](modules/workQueryFreshness.md)
979. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
980. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
981. [useAdminAccess](modules/useAdminAccess.md)
982. [useAdminView](modules/useAdminView.md)
983. [AdminUnlockButton](modules/AdminUnlockButton.md)
984. [AdminViewIndicator](modules/AdminViewIndicator.md)
985. [ReadOnlySessionFieldset](modules/ReadOnlySessionFieldset.md)
986. [Modal](modules/Modal.md)
987. [ConfirmDialog](modules/ConfirmDialog.md)
988. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
989. [useConfirmDialog](modules/useConfirmDialog.md)
990. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
991. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
992. [QuotaChangeDialog](modules/QuotaChangeDialog.md)
993. [SlideOverDrawer](modules/SlideOverDrawer.md)
994. [useAdminView.test](modules/useAdminView.test.md)
995. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
996. [adminView](modules/adminView.md)
997. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
998. [deliveryRefusals.en](modules/deliveryRefusals.en.md)
999. [deliveryRefusals.ru](modules/deliveryRefusals.ru.md)
1000. [emptyStates](modules/emptyStates.md)
1001. [emptyStates.test](modules/emptyStates.test.md)
1002. [firstRun](modules/firstRun.md)
1003. [githubReads.ru](modules/githubReads.ru.md)
1004. [landing.en](modules/landing.en.md)
1005. [landing.ru](modules/landing.ru.md)
1006. [literals.ru](modules/literals.ru.md)
1007. [modelSelection.ru](modules/modelSelection.ru.md)
1008. [operatingTeams.en](modules/operatingTeams.en.md)
1009. [operatingTeams.ru](modules/operatingTeams.ru.md)
1010. [ownWork.ru](modules/ownWork.ru.md)
1011. [ownerApproval.en](modules/ownerApproval.en.md)
1012. [ownerApproval.ru](modules/ownerApproval.ru.md)
1013. [pagination](modules/pagination.md)
1014. [plan.ru](modules/plan.ru.md)
1015. [planApply.ru](modules/planApply.ru.md)
1016. [planDays.en](modules/planDays.en.md)
1017. [planDays.ru](modules/planDays.ru.md)
1018. [planSchedule](modules/planSchedule.md)
1019. [planWork](modules/planWork.md)
1020. [planningInputMessages](modules/planningInputMessages.md)
1021. [quotaAdmin.en](modules/quotaAdmin.en.md)
1022. [quotaAdmin.ru](modules/quotaAdmin.ru.md)
1023. [surfaces.ru](modules/surfaces.ru.md)
1024. [taskLabels.en](modules/taskLabels.en.md)
1025. [taskLabels.ru](modules/taskLabels.ru.md)
1026. [teamwork.en](modules/teamwork.en.md)
1027. [teamwork.ru](modules/teamwork.ru.md)
1028. [timeEntries](modules/timeEntries.md)
1029. [triageViews.en](modules/triageViews.en.md)
1030. [resources.en](modules/resources.en.md)
1031. [englishNames.test](modules/englishNames.test.md)
1032. [i18n](modules/i18n.md)
1033. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
1034. [SavedViewDialogs](modules/SavedViewDialogs.md)
1035. [triageUtils](modules/triageUtils.md)
1036. [StatusPill](modules/StatusPill.md)
1037. [TriageToolbar](modules/TriageToolbar.md)
1038. [triageUtils.test](modules/triageUtils.test.md)
1039. [requestFailure.test](modules/requestFailure.test.md)
1040. [dateLocale](modules/dateLocale.md)
1041. [InteractiveCalendar](modules/InteractiveCalendar.md)
1042. [planWork.test](modules/planWork.test.md)
1043. [schedulingDisplay](modules/schedulingDisplay.md)
1044. [seedDisplay](modules/seedDisplay.md)
1045. [SavedViewsControl](modules/SavedViewsControl.md)
1046. [triageViews.ru](modules/triageViews.ru.md)
1047. [waitingWork.ru](modules/waitingWork.ru.md)
1048. [resources.ru](modules/resources.ru.md)
1049. [directoryModel.test](modules/directoryModel.test.md)
1050. [manifestCodes.test](modules/manifestCodes.test.md)
1051. [formatsAndWording.test](modules/formatsAndWording.test.md)
1052. [i18n.test](modules/i18n.test.md)
1053. [nextStepKinds.test](modules/nextStepKinds.test.md)
1054. [russianNames.test](modules/russianNames.test.md)
1055. [seedDisplay.test](modules/seedDisplay.test.md)
1056. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
1057. [destinations](modules/destinations.md)
1058. [legacyPaths](modules/legacyPaths.md)
1059. [LegacyRedirect](modules/LegacyRedirect.md)
1060. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
1061. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
1062. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
1063. [routeModules](modules/routeModules.md)
1064. [DocumentMetadata](modules/DocumentMetadata.md)
1065. [destinations.test](modules/destinations.test.md)
1066. [helpContexts](modules/helpContexts.md)
1067. [helpContexts.test](modules/helpContexts.test.md)
1068. [scopeParams](modules/scopeParams.md)
1069. [namedIteration](modules/namedIteration.md)
1070. [namedIteration.test](modules/namedIteration.test.md)
1071. [workScope](modules/workScope.md)
1072. [useScopeLink](modules/useScopeLink.md)
1073. [frontend_src_components_capacity_QuotaReading](modules/frontend_src_components_capacity_QuotaReading.md)
1074. [UndispatchableAgentRows](modules/UndispatchableAgentRows.md)
1075. [Breadcrumbs](modules/Breadcrumbs.md)
1076. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
1077. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
1078. [PlanReturnBar](modules/PlanReturnBar.md)
1079. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
1080. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
1081. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
1082. [QuotaWindowRow](modules/QuotaWindowRow.md)
1083. [SetupReturnBar](modules/SetupReturnBar.md)
1084. [useScopeLink.test](modules/useScopeLink.test.md)
1085. [workScope.test](modules/workScope.test.md)
1086. [scopeParams.check.test](modules/scopeParams.check.test.md)
1087. [teamRecords](modules/teamRecords.md)
1088. [TeamRecordLink](modules/TeamRecordLink.md)
1089. [workspaces](modules/workspaces.md)
1090. [workspaces.test](modules/workspaces.test.md)
1091. [LandingPage](modules/LandingPage.md)
1092. [NotFoundPage](modules/NotFoundPage.md)
1093. [healthService](modules/healthService.md)
1094. [SystemHealthPanel](modules/SystemHealthPanel.md)
1095. [stepUp](modules/stepUp.md)
1096. [iterationStore](modules/iterationStore.md)
1097. [iterationStore.test](modules/iterationStore.test.md)
1098. [themeStore](modules/themeStore.md)
1099. [BareLayout](modules/BareLayout.md)
1100. [colorRoles.test](modules/colorRoles.test.md)
1101. [planning-masters.test](modules/planning-masters.test.md)
1102. [accessibilityInvariants](modules/accessibilityInvariants.md)
1103. [adminAccessMock](modules/adminAccessMock.md)
1104. [apiContract](modules/apiContract.md)
1105. [apiContract.test](modules/apiContract.test.md)
1106. [deliveryEvidence](modules/deliveryEvidence.md)
1107. [modelAwareRouting](modules/modelAwareRouting.md)
1108. [taskDetail](modules/taskDetail.md)
1109. [fixtures_waitingWork](modules/fixtures_waitingWork.md)
1110. [githubReadsRefusal](modules/githubReadsRefusal.md)
1111. [identityFixtures](modules/identityFixtures.md)
1112. [adminSession](modules/adminSession.md)
1113. [labelLookupFixtures](modules/labelLookupFixtures.md)
1114. [lintRules.test](modules/lintRules.test.md)
1115. [narrowScreen](modules/narrowScreen.md)
1116. [pageChrome](modules/pageChrome.md)
1117. [renderWithProviders](modules/renderWithProviders.md)
1118. [AdminViewIndicator.test](modules/AdminViewIndicator.test.md)
1119. [QuotaReading.states.test](modules/QuotaReading.states.test.md)
1120. [DisabledControl.test](modules/DisabledControl.test.md)
1121. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
1122. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
1123. [BareLayout.test](modules/BareLayout.test.md)
1124. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
1125. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
1126. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
1127. [SettingsUnsavedBar.test](modules/SettingsUnsavedBar.test.md)
1128. [AcceptedCriteria.test](modules/AcceptedCriteria.test.md)
1129. [FilterBar.test](modules/FilterBar.test.md)
1130. [OverflowMenu.test](modules/OverflowMenu.test.md)
1131. [PageLayout.test](modules/PageLayout.test.md)
1132. [ViewSwitch.test](modules/ViewSwitch.test.md)
1133. [useReadOnly.test](modules/useReadOnly.test.md)
1134. [LandingPage.test](modules/LandingPage.test.md)
1135. [renderWithProviders.test](modules/renderWithProviders.test.md)
1136. [routeRegistry](modules/routeRegistry.md)
1137. [setup](modules/setup.md)
1138. [taskServiceMock](modules/taskServiceMock.md)
1139. [types_agent](modules/types_agent.md)
1140. [analyticsScope](modules/analyticsScope.md)
1141. [types_calendar](modules/types_calendar.md)
1142. [deliveryMetrics](modules/deliveryMetrics.md)
1143. [emailSettings](modules/emailSettings.md)
1144. [executionUsage](modules/executionUsage.md)
1145. [types_gantt](modules/types_gantt.md)
1146. [types_github](modules/types_github.md)
1147. [types_iteration](modules/types_iteration.md)
1148. [types_label](modules/types_label.md)
1149. [outboundWebhook](modules/outboundWebhook.md)
1150. [types_project](modules/types_project.md)
1151. [quota](modules/quota.md)
1152. [types_release](modules/types_release.md)
1153. [requestSource](modules/requestSource.md)
1154. [savedView](modules/savedView.md)
1155. [schedulingRules](modules/schedulingRules.md)
1156. [EffortModifierCard](modules/EffortModifierCard.md)
1157. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
1158. [SchedulingPassCard](modules/SchedulingPassCard.md)
1159. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
1160. [supplierQuota](modules/supplierQuota.md)
1161. [systemSettings](modules/systemSettings.md)
1162. [types_task](modules/types_task.md)
1163. [types_team](modules/types_team.md)
1164. [types_template](modules/types_template.md)
1165. [types_triage](modules/types_triage.md)
1166. [workMetrics](modules/workMetrics.md)
1167. [agentAccess](modules/agentAccess.md)
1168. [useAgentAccess](modules/useAgentAccess.md)
1169. [agentReason](modules/agentReason.md)
1170. [useAgentReasonRefusal](modules/useAgentReasonRefusal.md)
1171. [AuditedChangeDialog](modules/AuditedChangeDialog.md)
1172. [AuditedChangeDialog.test](modules/AuditedChangeDialog.test.md)
1173. [agentReason.test](modules/agentReason.test.md)
1174. [commandReason](modules/commandReason.md)
1175. [commandReason.test](modules/commandReason.test.md)
1176. [copyText](modules/copyText.md)
1177. [CopyableBlock](modules/CopyableBlock.md)
1178. [copyText.test](modules/copyText.test.md)
1179. [focusLifecycle](modules/focusLifecycle.md)
1180. [useRefocusAfterRefusal](modules/useRefocusAfterRefusal.md)
1181. [useRefocusAfterRefusal.test](modules/useRefocusAfterRefusal.test.md)
1182. [focusLifecycle.test](modules/focusLifecycle.test.md)
1183. [formatDate](modules/formatDate.md)
1184. [AgentAdminSessionBanner](modules/AgentAdminSessionBanner.md)
1185. [ReleaseDeploymentHistory](modules/ReleaseDeploymentHistory.md)
1186. [ModelCatalog](modules/ModelCatalog.md)
1187. [ModelBindings](modules/ModelBindings.md)
1188. [RuntimeIdentity](modules/RuntimeIdentity.md)
1189. [TriageRow](modules/TriageRow.md)
1190. [datedText](modules/datedText.md)
1191. [russianDatePunctuation.test](modules/russianDatePunctuation.test.md)
1192. [graphLimitError](modules/graphLimitError.md)
1193. [modelRouting](modules/modelRouting.md)
1194. [modelRouting.test](modules/modelRouting.test.md)
1195. [refusalSentences](modules/refusalSentences.md)
1196. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
1197. [MergeHoldNote](modules/MergeHoldNote.md)
1198. [PipelineMergeHold](modules/PipelineMergeHold.md)
1199. [RefusalNextStepNote.test](modules/RefusalNextStepNote.test.md)
1200. [safeUrl](modules/safeUrl.md)
1201. [sessionMode](modules/sessionMode.md)
1202. [apiError](modules/apiError.md)
1203. [QueryState](modules/QueryState.md)
1204. [ReviewerFeasibilityPanel](modules/ReviewerFeasibilityPanel.md)
1205. [StaffingRoster](modules/StaffingRoster.md)
1206. [LabelLookupNotice](modules/LabelLookupNotice.md)
1207. [OperatingTeamField](modules/OperatingTeamField.md)
1208. [GitHubReadsOffNote](modules/GitHubReadsOffNote.md)
1209. [TaskLabelNotice](modules/TaskLabelNotice.md)
1210. [taskEditorContract](modules/taskEditorContract.md)
1211. [TaskBriefEditor](modules/TaskBriefEditor.md)
1212. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
1213. [RequestFailureText](modules/RequestFailureText.md)
1214. [TriageDraftPreview](modules/TriageDraftPreview.md)
1215. [TriageSuggestions](modules/TriageSuggestions.md)
1216. [TriageViewMessages](modules/TriageViewMessages.md)
1217. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
1218. [mutationFeedback.test](modules/mutationFeedback.test.md)
1219. [fixtures_ownerApproval](modules/fixtures_ownerApproval.md)
1220. [adminAccess](modules/adminAccess.md)
1221. [api](modules/api.md)
1222. [identityService](modules/identityService.md)
1223. [AdminKeyUsagePanel](modules/AdminKeyUsagePanel.md)
1224. [AdminKeyUsagePanel.test](modules/AdminKeyUsagePanel.test.md)
1225. [AdminMembersPanel](modules/AdminMembersPanel.md)
1226. [AdminMembersPanel.test](modules/AdminMembersPanel.test.md)
1227. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
1228. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
1229. [LocalAdminCodeForm](modules/LocalAdminCodeForm.md)
1230. [AdminAccessPanel](modules/AdminAccessPanel.md)
1231. [useAdminUnlock](modules/useAdminUnlock.md)
1232. [AdminLockedSurface](modules/AdminLockedSurface.md)
1233. [AdminLockedSurface.test](modules/AdminLockedSurface.test.md)
1234. [AdminAccessGate](modules/AdminAccessGate.md)
1235. [AgentAdminSession.test](modules/AgentAdminSession.test.md)
1236. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
1237. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
1238. [StepUpPrompt](modules/StepUpPrompt.md)
1239. [StepUpPrompt.test](modules/StepUpPrompt.test.md)
1240. [NativeConnectionPage](modules/NativeConnectionPage.md)
1241. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
1242. [agentService](modules/agentService.md)
1243. [AgentTeamRemovalDialog](modules/AgentTeamRemovalDialog.md)
1244. [AgentWaitingRemovalDialog](modules/AgentWaitingRemovalDialog.md)
1245. [ConnectionSteps](modules/ConnectionSteps.md)
1246. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
1247. [PMHarnessPanel](modules/PMHarnessPanel.md)
1248. [teamQueries](modules/teamQueries.md)
1249. [IdentityChangeRemedy](modules/IdentityChangeRemedy.md)
1250. [IdentityChangeRemedy.test](modules/IdentityChangeRemedy.test.md)
1251. [useDirectoryTeams](modules/useDirectoryTeams.md)
1252. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
1253. [useWaitingAgents](modules/useWaitingAgents.md)
1254. [agentService.contract.test](modules/agentService.contract.test.md)
1255. [agentService.reason.test](modules/agentService.reason.test.md)
1256. [agentService.refusal.test](modules/agentService.refusal.test.md)
1257. [agentService.test](modules/agentService.test.md)
1258. [api.stepUp.test](modules/api.stepUp.test.md)
1259. [deliveryMetricsService](modules/deliveryMetricsService.md)
1260. [discussionService](modules/discussionService.md)
1261. [TaskDiscussion](modules/TaskDiscussion.md)
1262. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
1263. [emailSettingsService](modules/emailSettingsService.md)
1264. [executionUsageService](modules/executionUsageService.md)
1265. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
1266. [ganttService](modules/ganttService.md)
1267. [ganttService.test](modules/ganttService.test.md)
1268. [githubService](modules/githubService.md)
1269. [labelService](modules/labelService.md)
1270. [LabelSelector](modules/LabelSelector.md)
1271. [LabelSelector.test](modules/LabelSelector.test.md)
1272. [useTaskLabels](modules/useTaskLabels.md)
1273. [operatingTeamService](modules/operatingTeamService.md)
1274. [iterationImportMapping](modules/iterationImportMapping.md)
1275. [iterationImportMapping.test](modules/iterationImportMapping.test.md)
1276. [useOperatingTeamChoices](modules/useOperatingTeamChoices.md)
1277. [outboundWebhookService](modules/outboundWebhookService.md)
1278. [planShareService](modules/planShareService.md)
1279. [PlanShareSection](modules/PlanShareSection.md)
1280. [PlanShareSection.test](modules/PlanShareSection.test.md)
1281. [planningInputService](modules/planningInputService.md)
1282. [usePlanningObservation](modules/usePlanningObservation.md)
1283. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
1284. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
1285. [calendarService](modules/calendarService.md)
1286. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
1287. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
1288. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
1289. [exportService](modules/exportService.md)
1290. [iterationService](modules/iterationService.md)
1291. [CapacityIssueList](modules/CapacityIssueList.md)
1292. [CapacityIssueList.test](modules/CapacityIssueList.test.md)
1293. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
1294. [QuotaReviewPanel](modules/QuotaReviewPanel.md)
1295. [QuotaReviewPanel.test](modules/QuotaReviewPanel.test.md)
1296. [PlanOwnerApprovals](modules/PlanOwnerApprovals.md)
1297. [planProgress.test](modules/planProgress.test.md)
1298. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
1299. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
1300. [useWorkScope](modules/useWorkScope.md)
1301. [useAnalyticsScope](modules/useAnalyticsScope.md)
1302. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
1303. [useWorkScope.test](modules/useWorkScope.test.md)
1304. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
1305. [IdentityProvider](modules/IdentityProvider.md)
1306. [useLiveWindow.test](modules/useLiveWindow.test.md)
1307. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
1308. [planningInputService.test](modules/planningInputService.test.md)
1309. [projectService](modules/projectService.md)
1310. [useStaffingRoster](modules/useStaffingRoster.md)
1311. [IterationForm](modules/IterationForm.md)
1312. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
1313. [IterationForm.test](modules/IterationForm.test.md)
1314. [IterationImportDialog](modules/IterationImportDialog.md)
1315. [ScopeBar](modules/ScopeBar.md)
1316. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
1317. [ScopeBar.test](modules/ScopeBar.test.md)
1318. [AddMilestoneModal](modules/AddMilestoneModal.md)
1319. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
1320. [ProjectIterationsSection.test](modules/ProjectIterationsSection.test.md)
1321. [SetDatesPopover](modules/SetDatesPopover.md)
1322. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
1323. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
1324. [PMProjectOwnership](modules/PMProjectOwnership.md)
1325. [CreateProjectModal](modules/CreateProjectModal.md)
1326. [FirstRunLanding](modules/FirstRunLanding.md)
1327. [FirstRunLanding.test](modules/FirstRunLanding.test.md)
1328. [useFirstRunProgress](modules/useFirstRunProgress.md)
1329. [useGetStarted](modules/useGetStarted.md)
1330. [useNextSetupAction](modules/useNextSetupAction.md)
1331. [NextStepEmptyState](modules/NextStepEmptyState.md)
1332. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
1333. [releaseService](modules/releaseService.md)
1334. [ReleaseArchiveForm](modules/ReleaseArchiveForm.md)
1335. [ReleaseMoveForm](modules/ReleaseMoveForm.md)
1336. [requestSourceService](modules/requestSourceService.md)
1337. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1338. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1339. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1340. [savedViewService](modules/savedViewService.md)
1341. [triageViewList](modules/triageViewList.md)
1342. [schedulingRulesService](modules/schedulingRulesService.md)
1343. [sessionService](modules/sessionService.md)
1344. [snapshotService](modules/snapshotService.md)
1345. [snapshotVersions.test](modules/snapshotVersions.test.md)
1346. [supplierQuotaService](modules/supplierQuotaService.md)
1347. [QuotaCostLimits](modules/QuotaCostLimits.md)
1348. [supplierQuotaService.contract.test](modules/supplierQuotaService.contract.test.md)
1349. [systemSettingsService](modules/systemSettingsService.md)
1350. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
1351. [IdentityProvider.language.test](modules/IdentityProvider.language.test.md)
1352. [taskService](modules/taskService.md)
1353. [NotificationsPanel](modules/NotificationsPanel.md)
1354. [DeliveryDependencies](modules/DeliveryDependencies.md)
1355. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
1356. [ImportTasksModal](modules/ImportTasksModal.md)
1357. [MetricCount](modules/MetricCount.md)
1358. [OwnerApprovalNotice](modules/OwnerApprovalNotice.md)
1359. [QuickCapture](modules/QuickCapture.md)
1360. [QuickCapture.test](modules/QuickCapture.test.md)
1361. [TaskContextSummary](modules/TaskContextSummary.md)
1362. [TaskDependencySelector](modules/TaskDependencySelector.md)
1363. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1364. [TaskMergeDialog](modules/TaskMergeDialog.md)
1365. [TaskPostponeForm](modules/TaskPostponeForm.md)
1366. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
1367. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
1368. [TaskReviewHistory](modules/TaskReviewHistory.md)
1369. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1370. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
1371. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
1372. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
1373. [tasks_ownerApproval](modules/tasks_ownerApproval.md)
1374. [TaskApprovalsPanel](modules/TaskApprovalsPanel.md)
1375. [TaskApprovalsPanel.test](modules/TaskApprovalsPanel.test.md)
1376. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
1377. [useTaskDeliveryFacts](modules/useTaskDeliveryFacts.md)
1378. [TriageActionModal](modules/TriageActionModal.md)
1379. [TriageList](modules/TriageList.md)
1380. [TriageList.test](modules/TriageList.test.md)
1381. [overviewBacklog](modules/overviewBacklog.md)
1382. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
1383. [teamService](modules/teamService.md)
1384. [TeamForm](modules/TeamForm.md)
1385. [TeamForm.test](modules/TeamForm.test.md)
1386. [capacityMutations](modules/capacityMutations.md)
1387. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
1388. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
1389. [VacationManager](modules/VacationManager.md)
1390. [AssigneePicker](modules/AssigneePicker.md)
1391. [useTaskRowEdits](modules/useTaskRowEdits.md)
1392. [useIterationRowData](modules/useIterationRowData.md)
1393. [AgentDeletionDialog](modules/AgentDeletionDialog.md)
1394. [ActorDirectoryBrowser](modules/ActorDirectoryBrowser.md)
1395. [ImportTeamModal](modules/ImportTeamModal.md)
1396. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
1397. [ModelCleanupDialog](modules/ModelCleanupDialog.md)
1398. [ProfileMergeDialog](modules/ProfileMergeDialog.md)
1399. [ProfileMergeDialog.test](modules/ProfileMergeDialog.test.md)
1400. [ProfileSetupKey](modules/ProfileSetupKey.md)
1401. [TeamCleanupDialog](modules/TeamCleanupDialog.md)
1402. [TeamManifestForm](modules/TeamManifestForm.md)
1403. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
1404. [AgentManifestWorkflow.failures.test](modules/AgentManifestWorkflow.failures.test.md)
1405. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
1406. [AgentTeams](modules/AgentTeams.md)
1407. [TeamRequestAdvice.test](modules/TeamRequestAdvice.test.md)
1408. [VacationCsvImport](modules/VacationCsvImport.md)
1409. [sampleProject](modules/sampleProject.md)
1410. [SampleProjectAction](modules/SampleProjectAction.md)
1411. [LocalProfilePicker](modules/LocalProfilePicker.md)
1412. [GetStartedPanel](modules/GetStartedPanel.md)
1413. [AccountMenu](modules/AccountMenu.md)
1414. [UserSessionBadge](modules/UserSessionBadge.md)
1415. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
1416. [IdentityProvider.test](modules/IdentityProvider.test.md)
1417. [assignmentOptions](modules/assignmentOptions.md)
1418. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
1419. [PlanReviewSection](modules/PlanReviewSection.md)
1420. [templateService](modules/templateService.md)
1421. [timeEntryService](modules/timeEntryService.md)
1422. [useTimeEntries](modules/useTimeEntries.md)
1423. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
1424. [TimeEntriesReport](modules/TimeEntriesReport.md)
1425. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
1426. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
1427. [timeEntryService.test](modules/timeEntryService.test.md)
1428. [triageService](modules/triageService.md)
1429. [AppSidebar](modules/AppSidebar.md)
1430. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
1431. [AppSidebar.test](modules/AppSidebar.test.md)
1432. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
1433. [TriageDetailPanel](modules/TriageDetailPanel.md)
1434. [TriageConvertSource](modules/TriageConvertSource.md)
1435. [usePlanningReadiness](modules/usePlanningReadiness.md)
1436. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
1437. [planningScope.test](modules/planningScope.test.md)
1438. [taskServiceMock.test](modules/taskServiceMock.test.md)
1439. [workspaceApi](modules/workspaceApi.md)
1440. [pageChrome.test](modules/pageChrome.test.md)
1441. [scopedPageRender.test](modules/scopedPageRender.test.md)
1442. [apiError.personProfile.test](modules/apiError.personProfile.test.md)
1443. [apiError.reason.test](modules/apiError.reason.test.md)
1444. [apiError.routing.test](modules/apiError.routing.test.md)
1445. [apiError.test](modules/apiError.test.md)
1446. [describeRefusal](modules/describeRefusal.md)
1447. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
1448. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
1449. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
1450. [TaskRecordAcceptance](modules/TaskRecordAcceptance.md)
1451. [protectedQueries](modules/protectedQueries.md)
1452. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1453. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1454. [useReviewerFeasibility](modules/useReviewerFeasibility.md)
1455. [PlanQuotaWindows](modules/PlanQuotaWindows.md)
1456. [AgentAccessPanel](modules/AgentAccessPanel.md)
1457. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1458. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1459. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1460. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1461. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1462. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1463. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1464. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1465. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1466. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1467. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1468. [usePipeline](modules/usePipeline.md)
1469. [usePipelineBoard](modules/usePipelineBoard.md)
1470. [AgentQuotaCoveragePanel](modules/AgentQuotaCoveragePanel.md)
1471. [ConnectSupplierAccount](modules/ConnectSupplierAccount.md)
1472. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1473. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1474. [ModelQuotaLinks](modules/ModelQuotaLinks.md)
1475. [AgentModelAdministration](modules/AgentModelAdministration.md)
1476. [ModelQuotaLinks.test](modules/ModelQuotaLinks.test.md)
1477. [QuotaAccountAgents](modules/QuotaAccountAgents.md)
1478. [QuotaModelWeights](modules/QuotaModelWeights.md)
1479. [RegisterAgentDialog](modules/RegisterAgentDialog.md)
1480. [TeamConnect](modules/TeamConnect.md)
1481. [TeamRequestRefusals.test](modules/TeamRequestRefusals.test.md)
1482. [routingCheck](modules/routingCheck.md)
1483. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1484. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1485. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1486. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1487. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1488. [TaskSelectionBar](modules/TaskSelectionBar.md)
1489. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1490. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1491. [ContextHelp](modules/ContextHelp.md)
1492. [AppTopNav](modules/AppTopNav.md)
1493. [AppTopNav.test](modules/AppTopNav.test.md)
1494. [ContextHelp.test](modules/ContextHelp.test.md)
1495. [shellViewport.test](modules/shellViewport.test.md)
1496. [AccountMenu.test](modules/AccountMenu.test.md)
1497. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1498. [taskFilterDefaults](modules/taskFilterDefaults.md)
1499. [TaskFiltersBar](modules/TaskFiltersBar.md)
1500. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1501. [taskViewParams](modules/taskViewParams.md)
1502. [taskViewParams.test](modules/taskViewParams.test.md)
1503. [taskViewState](modules/taskViewState.md)
1504. [savedViewState](modules/savedViewState.md)
1505. [useSavedViewManager](modules/useSavedViewManager.md)
1506. [useTriageSavedView](modules/useTriageSavedView.md)
1507. [savedViewState.test](modules/savedViewState.test.md)
1508. [taskFilters](modules/taskFilters.md)
1509. [taskFilters.test](modules/taskFilters.test.md)
1510. [taskState](modules/taskState.md)
1511. [ReleaseForm](modules/ReleaseForm.md)
1512. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1513. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1514. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1515. [StatusChangeControl](modules/StatusChangeControl.md)
1516. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1517. [taskSearchResults](modules/taskSearchResults.md)
1518. [CommandMenu](modules/CommandMenu.md)
1519. [AppShell](modules/AppShell.md)
1520. [App](modules/App.md)
1521. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1522. [AppShell.test](modules/AppShell.test.md)
1523. [CommandMenu.test](modules/CommandMenu.test.md)
1524. [identityBanners.test](modules/identityBanners.test.md)
1525. [deliveryState](modules/deliveryState.md)
1526. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
1527. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
1528. [heldAcceptance](modules/heldAcceptance.md)
1529. [TaskHeldAcceptance](modules/TaskHeldAcceptance.md)
1530. [taskStateChip](modules/taskStateChip.md)
1531. [PlanAgentDefinitionSection](modules/PlanAgentDefinitionSection.md)
1532. [DefinitionReasonsChip](modules/DefinitionReasonsChip.md)
1533. [agentDispatch](modules/agentDispatch.md)
1534. [useAgentRowFacts](modules/useAgentRowFacts.md)
1535. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
1536. [useTaskReviewer](modules/useTaskReviewer.md)
1537. [TaskReviewer](modules/TaskReviewer.md)
1538. [TaskWorkPanel](modules/TaskWorkPanel.md)
1539. [TaskOwnWork.test](modules/TaskOwnWork.test.md)
1540. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1541. [TaskPostponement.test](modules/TaskPostponement.test.md)
1542. [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md)
1543. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1544. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1545. [agentDispatch.test](modules/agentDispatch.test.md)
1546. [agentTeamSetup_waitingWork](modules/agentTeamSetup_waitingWork.md)
1547. [useWaitingWork](modules/useWaitingWork.md)
1548. [WaitingWorkNotice](modules/WaitingWorkNotice.md)
1549. [deliveryState.test](modules/deliveryState.test.md)
1550. [src_main](modules/src_main.md)
1551. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1552. [teamMemberLabels](modules/teamMemberLabels.md)
1553. [InitiativeForm](modules/InitiativeForm.md)
1554. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1555. [RoadmapView](modules/RoadmapView.md)
1556. [RoadmapView.test](modules/RoadmapView.test.md)
1557. [sampleProject.test](modules/sampleProject.test.md)
1558. [templateDefaults](modules/templateDefaults.md)
1559. [ProjectForm](modules/ProjectForm.md)
1560. [ProjectForm.test](modules/ProjectForm.test.md)
1561. [TeamReview](modules/TeamReview.md)
1562. [OperatingTeams](modules/OperatingTeams.md)
1563. [OperatingTeams.test](modules/OperatingTeams.test.md)
1564. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1565. [visibleWork](modules/visibleWork.md)
1566. [overviewSignals](modules/overviewSignals.md)
1567. [overviewSignals.test](modules/overviewSignals.test.md)
1568. [visibleWork.test](modules/visibleWork.test.md)
1569. [workNumbers](modules/workNumbers.md)
1570. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
1571. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
1572. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1573. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1574. [OnTrackSummary](modules/OnTrackSummary.md)
1575. [StatusDistribution](modules/StatusDistribution.md)
1576. [IterationOutlook.test](modules/IterationOutlook.test.md)
1577. [QuotaTargetEditor](modules/QuotaTargetEditor.md)
1578. [CapacityTable](modules/CapacityTable.md)
1579. [QuotaUtilizationPanel](modules/QuotaUtilizationPanel.md)
1580. [TeamList](modules/TeamList.md)
1581. [CapacitySection](modules/CapacitySection.md)
1582. [CapacitySection.test](modules/CapacitySection.test.md)
1583. [QuotaCapacity.test](modules/QuotaCapacity.test.md)
1584. [GanttBarInputs](modules/GanttBarInputs.md)
1585. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
1586. [IterationCapacityLine](modules/IterationCapacityLine.md)
1587. [TeamList.test](modules/TeamList.test.md)
1588. [IterationList](modules/IterationList.md)
1589. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1590. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1591. [PlanBlockersSection](modules/PlanBlockersSection.md)
1592. [PlanBlockersSection.test](modules/PlanBlockersSection.test.md)
1593. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
1594. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1595. [PlanScheduleSection](modules/PlanScheduleSection.md)
1596. [projectDetailShared](modules/projectDetailShared.md)
1597. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1598. [MilestonesSection](modules/MilestonesSection.md)
1599. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1600. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1601. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1602. [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md)
1603. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1604. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1605. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
1606. [PersonCapacity](modules/PersonCapacity.md)
1607. [PersonCapacity.test](modules/PersonCapacity.test.md)
1608. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1609. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
1610. [PipelineView](modules/PipelineView.md)
1611. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1612. [TaskForm](modules/TaskForm.md)
1613. [AssigneePicker.test](modules/AssigneePicker.test.md)
1614. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1615. [PlanWorkSection](modules/PlanWorkSection.md)
1616. [BacklogPanel](modules/BacklogPanel.md)
1617. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1618. [TaskForm.focusField.test](modules/TaskForm.focusField.test.md)
1619. [TaskForm.test](modules/TaskForm.test.md)
1620. [TaskFormSections.test](modules/TaskFormSections.test.md)
1621. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1622. [WorkMetricsLine](modules/WorkMetricsLine.md)
1623. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1624. [MetricCount.test](modules/MetricCount.test.md)
1625. [taskRowParts](modules/taskRowParts.md)
1626. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
1627. [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md)
1628. [KanbanCard](modules/KanbanCard.md)
1629. [KanbanColumn](modules/KanbanColumn.md)
1630. [KanbanColumn.test](modules/KanbanColumn.test.md)
1631. [TaskRow](modules/TaskRow.md)
1632. [StoppedWork.test](modules/StoppedWork.test.md)
1633. [TaskList](modules/TaskList.md)
1634. [TaskList.labels.test](modules/TaskList.labels.test.md)
1635. [TaskList.test](modules/TaskList.test.md)
1636. [TaskRow.test](modules/TaskRow.test.md)
1637. [effortDisplay.test](modules/effortDisplay.test.md)
1638. [ModelCardsView](modules/ModelCardsView.md)
1639. [TaskReassign](modules/TaskReassign.md)
1640. [TaskReadView](modules/TaskReadView.md)
1641. [OwnerApprovalNotice.test](modules/OwnerApprovalNotice.test.md)
1642. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1643. [TaskEditDrawer](modules/TaskEditDrawer.md)
1644. [GanttChart](modules/GanttChart.md)
1645. [GanttChart.test](modules/GanttChart.test.md)
1646. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1647. [ProjectTaskTree](modules/ProjectTaskTree.md)
1648. [ProjectTasksTab](modules/ProjectTasksTab.md)
1649. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1650. [KanbanBoard](modules/KanbanBoard.md)
1651. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1652. [KanbanBoard.test](modules/KanbanBoard.test.md)
1653. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1654. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1655. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1656. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1657. [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md)
1658. [TaskReadView.test](modules/TaskReadView.test.md)
1659. [TaskReassign.capability.test](modules/TaskReassign.capability.test.md)
1660. [TaskReassign.test](modules/TaskReassign.test.md)
1661. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1662. [claimExpiry.test](modules/claimExpiry.test.md)
1663. [deliveryCases.test](modules/deliveryCases.test.md)
1664. [deliveryLabels.test](modules/deliveryLabels.test.md)
1665. [deliveryReads.test](modules/deliveryReads.test.md)
1666. [ModelCardManagement](modules/ModelCardManagement.md)
1667. [ModelCardManagement.test](modules/ModelCardManagement.test.md)
1668. [ModelCardsView.test](modules/ModelCardsView.test.md)
1669. [QuotaLedger](modules/QuotaLedger.md)
1670. [QuotaAccountPanel](modules/QuotaAccountPanel.md)
1671. [QuotaAdministration](modules/QuotaAdministration.md)
1672. [QuotaAdministration.test](modules/QuotaAdministration.test.md)
1673. [TaskModelPicker](modules/TaskModelPicker.md)
1674. [QuotaReading.test](modules/QuotaReading.test.md)
1675. [TaskModelPicker.test](modules/TaskModelPicker.test.md)
1676. [TeamProfileManager](modules/TeamProfileManager.md)
1677. [TeamDirectory](modules/TeamDirectory.md)
1678. [WaitingWorkNotice.test](modules/WaitingWorkNotice.test.md)
1679. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
1680. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1681. [planEvidence](modules/planEvidence.md)
1682. [planCheckpoints.test](modules/planCheckpoints.test.md)
1683. [AnalyticsPage](modules/AnalyticsPage.md)
1684. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1685. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1686. [GanttPage](modules/GanttPage.md)
1687. [GanttPage.test](modules/GanttPage.test.md)
1688. [MyWorkPage](modules/MyWorkPage.md)
1689. [MyWorkPage.test](modules/MyWorkPage.test.md)
1690. [OverviewPage](modules/OverviewPage.md)
1691. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1692. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1693. [PlanPage](modules/PlanPage.md)
1694. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1695. [PlanIterations.test](modules/PlanIterations.test.md)
1696. [PlanPage.test](modules/PlanPage.test.md)
1697. [PlanSharePage](modules/PlanSharePage.md)
1698. [planningLinks.test](modules/planningLinks.test.md)
1699. [PlanSharePage.test](modules/PlanSharePage.test.md)
1700. [ProjectDetailPage](modules/ProjectDetailPage.md)
1701. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1702. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1703. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1704. [ProjectsPage](modules/ProjectsPage.md)
1705. [ProjectsPage.test](modules/ProjectsPage.test.md)
1706. [SettingsPage](modules/SettingsPage.md)
1707. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1708. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1709. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1710. [SettingsPage.test](modules/SettingsPage.test.md)
1711. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1712. [TasksPage](modules/TasksPage.md)
1713. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1714. [backlogScope.test](modules/backlogScope.test.md)
1715. [scopedPages.test](modules/scopedPages.test.md)
1716. [OverviewPage.test](modules/OverviewPage.test.md)
1717. [TasksPage.board.test](modules/TasksPage.board.test.md)
1718. [TasksPage.labels.test](modules/TasksPage.labels.test.md)
1719. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1720. [TasksPage.test](modules/TasksPage.test.md)
1721. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1722. [TeamPage](modules/TeamPage.md)
1723. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1724. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1725. [TeamPage.test](modules/TeamPage.test.md)
1726. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1727. [TriagePage](modules/TriagePage.md)
1728. [TriagePage.test](modules/TriagePage.test.md)
1729. [TriagePage.views.test](modules/TriagePage.views.test.md)
1730. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1731. [teamService.contract.test](modules/teamService.contract.test.md)
1732. [ganttChrome.test](modules/ganttChrome.test.md)
1733. [workNumbers.test](modules/workNumbers.test.md)
1734. [vite.config](modules/vite.config.md)
1735. [vitest.config](modules/vitest.config.md)
1736. [create_agent_actor](modules/create_agent_actor.md)
1737. [generate_workchord_keys](modules/generate_workchord_keys.md)
1738. [pm_harness](modules/pm_harness.md)
1739. [setup_agent_team](modules/setup_agent_team.md)
1740. [build_agent_skills](modules/build_agent_skills.md)
1741. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1742. [android_qualification](modules/android_qualification.md)
1743. [android_web_peer](modules/android_web_peer.md)
1744. [apt_runtime](modules/apt_runtime.md)
1745. [browser_performance](modules/browser_performance.md)
1746. [browser_planning_inputs](modules/browser_planning_inputs.md)
1747. [browser_worker](modules/browser_worker.md)
1748. [browser_managed_work](modules/browser_managed_work.md)
1749. [browser_write_readback](modules/browser_write_readback.md)
1750. [check_markdown_links](modules/check_markdown_links.md)
1751. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1752. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1753. [ci_runtime](modules/ci_runtime.md)
1754. [classify_change_scope](modules/classify_change_scope.md)
1755. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1756. [lane_report](modules/lane_report.md)
1757. [postgres_runtime](modules/postgres_runtime.md)
1758. [qualify_iteration_job](modules/qualify_iteration_job.md)
1759. [run_android_checks](modules/run_android_checks.md)
1760. [run_backend_checks](modules/run_backend_checks.md)
1761. [run_disposable_checks](modules/run_disposable_checks.md)
1762. [run_early_signal](modules/run_early_signal.md)
1763. [select_backend_tests](modules/select_backend_tests.md)
1764. [serve_disposable_api](modules/serve_disposable_api.md)
1765. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1766. [postgresql_usage](modules/postgresql_usage.md)
1767. [test_apt_runtime](modules/test_apt_runtime.md)
1768. [test_check_markdown_links](modules/test_check_markdown_links.md)
1769. [test_ci_runtime](modules/test_ci_runtime.md)
1770. [test_classify_change_scope](modules/test_classify_change_scope.md)
1771. [test_database_shards](modules/test_database_shards.md)
1772. [test_early_signal](modules/test_early_signal.md)
1773. [test_frontend_outside_reads](modules/test_frontend_outside_reads.md)
1774. [test_frontend_parts](modules/test_frontend_parts.md)
1775. [test_lane_report](modules/test_lane_report.md)
1776. [test_native_runtimes](modules/test_native_runtimes.md)
1777. [test_run_backend_checks](modules/test_run_backend_checks.md)
1778. [test_select_backend_tests](modules/test_select_backend_tests.md)
1779. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1780. [vitest_progress_reporter](modules/vitest_progress_reporter.md)
1781. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1782. [start_demo_workspace](modules/start_demo_workspace.md)
1783. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1784. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1785. [generate_client_contract](modules/generate_client_contract.md)
1786. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1787. [load_common](modules/load_common.md)
1788. [collect](modules/collect.md)
1789. [result](modules/result.md)
1790. [compare](modules/compare.md)
1791. [finalize](modules/finalize.md)
1792. [qualify](modules/qualify.md)
1793. [resilience](modules/resilience.md)
1794. [run](modules/run.md)
1795. [seal](modules/seal.md)
1796. [seed](modules/seed.md)
1797. [source_binding](modules/source_binding.md)
1798. [local_baseline](modules/local_baseline.md)
1799. [service_worksets](modules/service_worksets.md)
1800. [explorer_cards](modules/explorer_cards.md)
1801. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1802. [isolated_rehearsal](modules/isolated_rehearsal.md)
1803. [record_release_deployment](modules/record_release_deployment.md)
1804. [seed_adoption_env](modules/seed_adoption_env.md)
1805. [write_deployment_record](modules/write_deployment_record.md)

## Module-level side effects

| Module | Import-time calls |
|--------|-------------------|
| [admin_read](modules/admin_read.md) | `ADMIN_READ_ROUTES = frozenset`, `_SECRET_NAME_PARTS = frozenset` |
| [app_authority](modules/app_authority.md) | `AGENT_PROTOCOL_SOURCES = frozenset`, `_SUPPLIER_MEASUREMENT = ProjectlessWrite`, `WORKSPACE_READ_TABLES = frozenset`, `SHARED_READ_TABLES = frozenset` |
| [acceptance_artifacts](modules/acceptance_artifacts.md) | `RECEIPT_NAME = re.compile`, `PUBLIC_PIN_NAME = re.compile` |
| [build_identity](modules/build_identity.md) | `BUILD_IDENTITY_PATH = Path` |
| [demo_workspace](modules/demo_workspace.md) | `DELIVERY_SHA = hashlib.sha1(b'demo-workspace-delivery').hexdigest` |
| [iteration_ci](modules/iteration_ci.md) | `_NAMED_PLACES = ContextVar` |
| [iteration_limits](modules/iteration_limits.md) | `LATE_ARRIVAL = timedelta` |
| [iteration_reads](modules/iteration_reads.md) | `_CONTACT_TIMES = frozenset` |
| [iteration_release](modules/iteration_release.md) | `SHA = re.compile`, `ENVIRONMENT_NAME = re.compile`, `DEPLOYMENT_ENVIRONMENT = re.compile`, `REMOTE_NAME = re.compile`, `SHA256 = re.compile`, `HOOK_NAME = re.compile`, `JOURNAL_NAME = re.compile`, `PROTECTED_TEXT = re.compile` |
| [iteration_review](modules/iteration_review.md) | `SERVER_APPROVAL_FEATURES = frozenset` |
| [app_database](modules/app_database.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `engine = create_async_engine`, `install_database_instrumentation`, `async_session_maker = async_sessionmaker`, `_EXPLAIN_SCHEDULE_PATH = re.compile` |
| [database_config](modules/database_config.md) | `_POSTGRESQL_CONNECTION_QUERY_KEYS = frozenset`, `_APPLICATION_NAME_PATTERN = re.compile`, `_POSTGRESQL_ROLE_PATTERN = re.compile` |
| [catalog](modules/catalog.md) | `TARGET_OWNED_TABLES = frozenset`, `TEXT_JSON_COLUMNS = frozenset` |
| [database_migration_closeout](modules/database_migration_closeout.md) | `POSTGRESQL_VERSION_PATTERN = re.compile`, `SAFE_IDENTIFIER_PATTERN = re.compile`, `APPLICATION_VERSION_PATTERN = re.compile`, `RELEASE_GATE_IDS = tuple`, `NON_WAIVABLE_TASKS = frozenset`, `NON_WAIVABLE_GATES = frozenset` |
| [database_migration_cutover](modules/database_migration_cutover.md) | `SHA256_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `IMAGE_PATTERN = re.compile`, `GATE_IDS = tuple`, `OPERATOR_ROLES = frozenset`, `DOCUMENTATION_CHECKS = frozenset`, `QUALIFICATION_GATES = frozenset` |
| [source](modules/source.md) | `DRAIN_EVIDENCE_MAX_AGE = timedelta` |
| [transfer](modules/transfer.md) | `MIGRATION_LOADER_LOCK_NAMESPACE = int.from_bytes`, `REPAIR_OWNED_TABLES = frozenset` |
| [database_runtime](modules/database_runtime.md) | `logger = logging.getLogger`, `T = TypeVar`, `RETRYABLE_TRANSACTION_SQLSTATES = frozenset`, `RETRYABLE_CONNECTION_SQLSTATES = frozenset` |
| [http_authority](modules/http_authority.md) | `_STEP_UP_PATTERNS = tuple` |
| [app_main](modules/app_main.md) | `settings = get_settings`, `app = FastAPI`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.add_middleware`, `app.add_middleware`, `app.add_middleware`, `app.add_middleware`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `mount_mcp_http` |
| [app_maintenance](modules/app_maintenance.md) | `SAFE_HTTP_METHODS = frozenset`, `_CORRELATION_ID_PATTERN = re.compile` |
| [mcp_agent_tools](modules/mcp_agent_tools.md) | `_AGENT_ASSIGNMENT_CREATE_ADAPTER = TypeAdapter`, `_AGENT_ASSIGNMENT_UPDATE_ADAPTER = TypeAdapter`, `_AGENT_WORK_BEGIN_ADAPTER = TypeAdapter` |
| [mcp_server](modules/mcp_server.md) | `_http_agent_key = ContextVar`, `READ_ONLY_TOOL = ToolAnnotations`, `WRITE_TOOL = ToolAnnotations`, `REMOVAL_TOOL = ToolAnnotations`, `mcp = create_mcp_server` |
| [migrations_env](modules/migrations_env.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `config.set_main_option`, `run_migrations_offline`, `run_migrations_online` |
| [models_agent](modules/models_agent.md) | `TeamMemberProfile.agent_connected = column_property` |
| [models_calendar](modules/models_calendar.md) | `iteration_annual_calendars = Table`, `profile_annual_calendars = Table` |
| [delivery_observation](modules/delivery_observation.md) | `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen` |
| [models_execution_usage](modules/models_execution_usage.md) | `event.listen`, `event.listen` |
| [models_project](modules/models_project.md) | `_inherited = select(_parent.c.team_id).where(_parent.c.id == _project.c.initiative_id).correlate(_project).scalar_subquery`, `_effective = func.coalesce`, `Project.effective_team_id = column_property`, `Project._initiative_version = column_property`, `Project._roster_version = column_property` |
| [recovery](modules/recovery.md) | `event.listen` |
| [models_release](modules/models_release.md) | `release_tasks = Table` |
| [models_runtime_observation](modules/models_runtime_observation.md) | `event.listen` |
| [models_supplier_quota](modules/models_supplier_quota.md) | `AMOUNT_SCALE = Decimal`, `event.listen`, `event.listen`, `SUPPLIER_QUOTA_TABLES = frozenset` |
| [models_task_replacement](modules/models_task_replacement.md) | `Task.successor_task_id = column_property`, `Task.successor_kind = column_property` |
| [team_member](modules/team_member.md) | `TeamMember.assignee_kind = column_property` |
| [observability](modules/observability.md) | `logger = logging.getLogger` |
| [app_project_access](modules/app_project_access.md) | `EXPLAINED_STATUSES = frozenset` |
| [refusal_next_steps](modules/refusal_next_steps.md) | `_RECORD_PROVENANCE = _step`, `_ASSIGN_INDEPENDENT_VERIFIER = _step`, `_READY_TEAM_ACTOR = _step`, `KINDS = _index_kinds`, `NOT_REFUSAL_CODES = frozenset` |
| [routers_agent](modules/routers_agent.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [agent_catalog](modules/agent_catalog.md) | `router = APIRouter`, `OPERATOR_ATTESTATION = Depends` |
| [routers_agent_connect](modules/routers_agent_connect.md) | `router = APIRouter` |
| [routers_agent_planning](modules/routers_agent_planning.md) | `router = APIRouter` |
| [agent_skill_bundles](modules/agent_skill_bundles.md) | `router = APIRouter`, `well_known_router = APIRouter` |
| [calendars](modules/calendars.md) | `router = APIRouter` |
| [routers_capacity](modules/routers_capacity.md) | `router = APIRouter` |
| [delivery_dependencies](modules/delivery_dependencies.md) | `router = APIRouter` |
| [routers_discussion](modules/routers_discussion.md) | `router = APIRouter` |
| [routers_email_settings](modules/routers_email_settings.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [export](modules/export.md) | `router = APIRouter` |
| [routers_gantt](modules/routers_gantt.md) | `router = APIRouter` |
| [routers_github](modules/routers_github.md) | `router = APIRouter` |
| [routers_identity](modules/routers_identity.md) | `router = APIRouter`, `WORKSPACE_ADMIN_ROLES = frozenset`, `PROJECT_ROLES = frozenset` |
| [routers_intake](modules/routers_intake.md) | `router = APIRouter` |
| [iterations](modules/iterations.md) | `router = APIRouter` |
| [labels](modules/labels.md) | `router = APIRouter` |
| [routers_llm](modules/routers_llm.md) | `router = APIRouter` |
| [maintenance_windows](modules/maintenance_windows.md) | `router = APIRouter` |
| [routers_operating_teams](modules/routers_operating_teams.md) | `router = APIRouter` |
| [outbound_webhooks](modules/outbound_webhooks.md) | `router = APIRouter` |
| [plan_shares](modules/plan_shares.md) | `router = APIRouter` |
| [projects](modules/projects.md) | `router = APIRouter` |
| [request_sources](modules/request_sources.md) | `router = APIRouter` |
| [revision_headers](modules/revision_headers.md) | `HEADER_OR_BODY_CONTEXT = _declare`, `HEADER_CONTEXT = _declare`, `PREVIEW_CONTEXT = _declare`, `MERGE_CROSS_CHECK = _declare`, `TRANSITION_CONTEXT = _declare`, `CLEANUP_CONTEXT = _declare` |
| [saved_views](modules/saved_views.md) | `router = APIRouter` |
| [routers_scheduling_rules](modules/routers_scheduling_rules.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_session](modules/routers_session.md) | `router = APIRouter` |
| [snapshots](modules/snapshots.md) | `router = APIRouter` |
| [supplier_accounts](modules/supplier_accounts.md) | `router = APIRouter`, `Admin = Depends` |
| [routers_system_settings](modules/routers_system_settings.md) | `router = APIRouter` |
| [routers_task_domain](modules/routers_task_domain.md) | `router = APIRouter` |
| [tasks](modules/tasks.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_team](modules/routers_team.md) | `router = APIRouter`, `router.include_router` |
| [templates](modules/templates.md) | `router = APIRouter` |
| [time_entries](modules/time_entries.md) | `router = APIRouter` |
| [routers_triage](modules/routers_triage.md) | `router = APIRouter` |
| [runtime_telemetry](modules/runtime_telemetry.md) | `worker_operation = ContextVar`, `metrics = MetricRegistry`, `activity = RuntimeActivity`, `correlation_id_context = ContextVar` |
| [schemas_agent](modules/schemas_agent.md) | `SUPPORTED_AGENT_SCOPES = frozenset`, `HARNESS_KIND_PATTERN = re.compile` |
| [agent_routing](modules/agent_routing.md) | `MAX_REASON_CODES = len` |
| [agent_team_setup](modules/agent_team_setup.md) | `_BINDING_KEY_RE = re.compile`, `AGENT_TEAM_ROLE_RULE_FIELDS = frozenset`, `SECRET_QUERY_KEYS = frozenset` |
| [schemas_gantt](modules/schemas_gantt.md) | `GanttTask.model_rebuild` |
| [schemas_model_card](modules/schemas_model_card.md) | `_NOT_NULL_ON_UPDATE = frozenset` |
| [schemas_network_access](modules/schemas_network_access.md) | `FINGERPRINT_PATTERN = re.compile` |
| [schemas_release](modules/schemas_release.md) | `DEPLOYMENT_CLOCK_SKEW = timedelta` |
| [schemas_supplier_quota](modules/schemas_supplier_quota.md) | `SupplierAccountResponse.model_rebuild`, `SupplierMeasurementResponse.model_rebuild` |
| [schemas_task](modules/schemas_task.md) | `TaskResponse.model_rebuild` |
| [admin_elevation](modules/admin_elevation.md) | `FAILURE_WINDOW = timedelta`, `LOCAL_CODE_LIFETIME = timedelta`, `WORKSPACE_ADMIN_ROLES = frozenset` |
| [admin_key_usage](modules/admin_key_usage.md) | `ADMIN_KEY_USE_WRITE_INTERVAL = timedelta` |
| [agent_dispatchability](modules/agent_dispatchability.md) | `ANY_TEAM = DispatchTeam` |
| [agent_readiness](modules/agent_readiness.md) | `DEFAULT_AGENT_CAPABILITY_SLUGS = frozenset`, `DEFINITION_CRITERION_KEYS = frozenset`, `DESCRIPTION_SIGNAL_PATTERN = re.compile`, `BULLET_PATTERN = re.compile` |
| [agent_routing_observability](modules/agent_routing_observability.md) | `MAX_ROUTING_OPERATIONAL_EXCLUSIONS = min`, `_COMMON_FIELDS = frozenset`, `_INTEGER_FIELDS = frozenset`, `_BOOLEAN_FIELDS = frozenset`, `_DIGEST_FIELDS = frozenset`, `_CODE_LIST_FIELDS = frozenset`, `_EXCLUSION_FIELDS = frozenset` |
| [agent_routing_policy](modules/agent_routing_policy.md) | `MODEL_FAILURE_CATEGORIES = frozenset`, `SERVER_OWNED_ROUTING_SNAPSHOT_SCHEMAS = frozenset`, `CONTEXT_TIER_ORDER = MappingProxyType`, `EFFORT_ORDER = MappingProxyType`, `COST_TIER_ORDER = MappingProxyType`, `LATENCY_TIER_ORDER = MappingProxyType`, `DIFFICULTY_BAND_ORDER = MappingProxyType`, `REVIEW_MODE_ORDER = MappingProxyType`, `ROUTING_SKILL_KEYS = frozenset`, `CAPABILITY_LABEL_SKILL_KEYS = MappingProxyType`, `REASON_CODE_RULES = MappingProxyType`, `ASSESSMENT_REASON_CODES = frozenset`, `VALID_ASSIGNMENT_INTENTS = MappingProxyType`, `EXECUTION_ROLES = frozenset`, `VERIFICATION_ROLES = frozenset`, `ROLE_PROFILE_ASSIGNMENT_MODES = MappingProxyType` |
| [agent_routing_rollout](modules/agent_routing_rollout.md) | `_BLOCKER_CODE_PATTERN = re.compile`, `_TOPOLOGY_ID_PATTERN = re.compile`, `_topology_readiness_context = ContextVar` |
| [agent_service](modules/agent_service.md) | `ALL_AGENT_SCOPES = sorted` |
| [agent_skill_bundle_service](modules/agent_skill_bundle_service.md) | `logger = logging.getLogger` |
| [agent_team_setup_service](modules/agent_team_setup_service.md) | `EXTRA_SCOPE_OPERATIONS = frozenset`, `TEAM_SETTINGS_FIELDS = frozenset`, `CALLER_PRESENCE_BLOCKERS = frozenset` |
| [agent_work_service](modules/agent_work_service.md) | `logger = logging.getLogger` |
| [assignee_recommendation_service](modules/assignee_recommendation_service.md) | `TOKEN_PATTERN = re.compile` |
| [capacity_service](modules/capacity_service.md) | `AbsenceRange = namedtuple` |
| [delivery_merge_gate](modules/delivery_merge_gate.md) | `MERGE_REMEDIES = tuple` |
| [email_settings_service](modules/email_settings_service.md) | `logger = logging.getLogger` |
| [execution_planning_window](modules/execution_planning_window.md) | `PLANNING_ONLY_FIELDS = frozenset` |
| [github_reconciliation_service](modules/github_reconciliation_service.md) | `_NEXT_ACTIONS_THAT_READ = frozenset` |
| [github_status_service](modules/github_status_service.md) | `logger = logging.getLogger` |
| [identity_service](modules/identity_service.md) | `LOGIN_ATTEMPT_LIFETIME = timedelta` |
| [import_review_service](modules/import_review_service.md) | `_DIGEST_PATTERN = re.compile` |
| [language_service](modules/language_service.md) | `_CYRILLIC_RE = re.compile`, `_LATIN_RE = re.compile`, `logger = logging.getLogger`, `SUPPLIER_QUOTA_ISSUE_CODES = frozenset` |
| [llm_service](modules/llm_service.md) | `logger = logging.getLogger`, `_BEARER = re.compile` |
| [maintenance_window_service](modules/maintenance_window_service.md) | `MAX_WINDOW = timedelta` |
| [merge_approval_service](modules/merge_approval_service.md) | `logger = logging.getLogger` |
| [services_network_access](modules/services_network_access.md) | `_SHARED_ADDRESS_SPACE = ipaddress.ip_network`, `_UNIQUE_LOCAL = ipaddress.ip_network` |
| [notification_service](modules/notification_service.md) | `logger = logging.getLogger` |
| [outbound_webhook_service](modules/outbound_webhook_service.md) | `logger = logging.getLogger` |
| [pipeline_filters](modules/pipeline_filters.md) | `_CHILD_IGNORED_FILTERS = dict.fromkeys` |
| [pipeline_read_service](modules/pipeline_read_service.md) | `STAGES = get_args` |
| [plan_checkpoints](modules/plan_checkpoints.md) | `REPORTED_TEAM_CODES = frozenset` |
| [planning_window_reconciliation](modules/planning_window_reconciliation.md) | `_EVIDENCE_DIGEST = re.compile`, `_SNAPSHOT_CACHE = OrderedDict`, `_CACHE_LOCK = Lock` |
| [pm_harness_service](modules/pm_harness_service.md) | `GRANT_LIFETIME = timedelta`, `SESSION_LIFETIME = timedelta` |
| [project_github_repository_service](modules/project_github_repository_service.md) | `_REPOSITORY = re.compile` |
| [quota_planning](modules/quota_planning.md) | `ADVISORY_ISSUE_CODES = frozenset`, `HUNDRED = Decimal`, `EPSILON = Decimal`, `NOON = time` |
| [routing_calibration_contract_service](modules/routing_calibration_contract_service.md) | `_REVIEW_CLOCK_SKEW = timedelta` |
| [scheduler_service](modules/scheduler_service.md) | `logger = logging.getLogger` |
| [scheduling_rules_service](modules/scheduling_rules_service.md) | `logger = logging.getLogger`, `CONDITION_PATTERN = re.compile` |
| [session_service](modules/session_service.md) | `_SESSION_TOKEN_PATTERN = re.compile`, `logger = logging.getLogger`, `_untrusted_proxy_seen = threading.Event`, `_untrusted_proxy_lock = threading.Lock` |
| [snapshot_service](modules/snapshot_service.md) | `SNAPSHOTS_DIR = Path`, `SNAPSHOT_REASON_PATTERN = re.compile`, `SNAPSHOT_FILENAME_PATTERN = re.compile` |
| [subscription_learning](modules/subscription_learning.md) | `MIN_EXPOSURE_HOURS = Decimal`, `MAX_RELATIVE_ERROR = Decimal` |
| [supplier_capacity_service](modules/supplier_capacity_service.md) | `MAX_EXPECTED_HOURS = Decimal`, `MIN_SAMPLE_HOURS = Decimal`, `HOUR = Decimal` |
| [supplier_quota_service](modules/supplier_quota_service.md) | `WEEK = timedelta`, `STALE_AFTER = timedelta`, `EARLY_RESET = timedelta`, `RESET_CORRECTION = timedelta`, `SESSION_REACH = timedelta`, `MAX_RESET_AHEAD = timedelta`, `MAX_SESSION_LIMIT_AHEAD = timedelta`, `CLOCK_SKEW = timedelta`, `HUNDRED = Decimal`, `ZERO = Decimal` |
| [supplier_run_service](modules/supplier_run_service.md) | `MEASUREMENT_GRACE = timedelta`, `REPORT_WAIT = timedelta`, `MIN_SAMPLE_HOURS = Decimal`, `MAX_CHARGE = Decimal`, `MILLION = Decimal`, `CACHE_WRITE_FACTOR = Decimal`, `RECENT_FLAGS = timedelta` |
| [system_settings_service](modules/system_settings_service.md) | `logger = logging.getLogger`, `LEGACY_EMAIL_SETTINGS_FILE = Path` |
| [task_display_state](modules/task_display_state.md) | `STORED_STATES = tuple` |
| [task_reactivation_service](modules/task_reactivation_service.md) | `logger = logging.getLogger` |
| [task_replacement_service](modules/task_replacement_service.md) | `logger = logging.getLogger` |
| [task_routing_service](modules/task_routing_service.md) | `_TEXT_ROUTING = re.compile`, `_FIRST_SENTENCE = re.compile`, `_INLINE = re.compile`, `_MOVES = re.compile`, `_REVIEWER = re.compile`, `_INDEPENDENT = re.compile` |
| [web_intake_service](modules/web_intake_service.md) | `default_web_intake_rate_limiter = WebIntakeRateLimiter` |
| [settings_read](modules/settings_read.md) | `READABLE_SETTINGS_PATHS = frozenset` |
| [agent_rationale](modules/agent_rationale.md) | `_BASE64URL = re.compile`, `_UNPRINTABLE = re.compile` |
| [command_reason](modules/command_reason.md) | `_UNPRINTABLE = re.compile`, `_ENCODED_VALUE = re.compile` |
| [github_links](modules/github_links.md) | `_FULL_COMMIT_SHA = re.compile` |
| [text_similarity](modules/text_similarity.md) | `TOKEN_PATTERN = re.compile` |
| [test_autonomy_foundation](modules/test_autonomy_foundation.md) | `NOW = datetime` |
| [test_server_acceptance](modules/test_server_acceptance.md) | `NOW = datetime.now(UTC).replace`, `PRIVATE_KEY = Ed25519PrivateKey.from_private_bytes`, `PUBLIC_KEY_BYTES = PRIVATE_KEY.public_key().public_bytes`, `PUBLIC_KEY_BASE64 = base64.b64encode(PUBLIC_KEY_BYTES).decode` |
| [test_work_package_service](modules/test_work_package_service.md) | `DIGESTS = tuple` |
| [conftest](modules/conftest.md) | `os.environ.setdefault`, `os.environ.setdefault`, `gc.set_threshold` |
| [test_postgresql_usage](modules/test_postgresql_usage.md) | `sys.path.insert` |
| [postgresql_migrations_env](modules/postgresql_migrations_env.md) | `run_migrations_offline`, `run_migrations_online` |
| [test_admin_key_usage_migration](modules/test_admin_key_usage_migration.md) | `MIGRATION = importlib.import_module` |
| [test_admin_step_up_migration](modules/test_admin_step_up_migration.md) | `MIGRATION = importlib.import_module` |
| [test_catalog_effort_migration](modules/test_catalog_effort_migration.md) | `_CATALOG_ROW = text` |
| [test_migration_chain_order](modules/test_migration_chain_order.md) | `_FILE_NUMBER = re.compile`, `LEGACY_OUT_OF_ORDER = frozenset` |
| [test_model_cards_migration](modules/test_model_cards_migration.md) | `_CARD = text` |
| [test_person_merge_approval_migration](modules/test_person_merge_approval_migration.md) | `MIGRATION = importlib.import_module` |
| [test_populated_history_migration](modules/test_populated_history_migration.md) | `PROJECTS_CREATED = datetime` |
| [test_profile_merge_tombstone_migration](modules/test_profile_merge_tombstone_migration.md) | `MIGRATION = importlib.import_module` |
| [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md) | `MIGRATION = importlib.import_module` |
| [test_release_move_archive_migration](modules/test_release_move_archive_migration.md) | `MIGRATION = importlib.import_module` |
| [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md) | `_CONTRACT_ROW = text` |
| [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md) | `_CATALOG_ROW = text`, `_KEY_ROW = text` |
| [test_run_harness_session_migration](modules/test_run_harness_session_migration.md) | `MIGRATION = importlib.import_module` |
| [test_task_approvals_migration](modules/test_task_approvals_migration.md) | `MIGRATION = importlib.import_module` |
| [test_task_postponement_migration](modules/test_task_postponement_migration.md) | `AT = datetime` |
| [test_task_supersession_migration](modules/test_task_supersession_migration.md) | `MIGRATION = importlib.import_module` |
| [test_workspace_admin_grant_migration](modules/test_workspace_admin_grant_migration.md) | `MIGRATION = importlib.import_module` |
| [test_android_cleanup](modules/test_android_cleanup.md) | `sys.path.insert` |
| [test_load_seed_postgresql](modules/test_load_seed_postgresql.md) | `sys.path.insert` |
| [test_load_tooling](modules/test_load_tooling.md) | `sys.path.insert` |
| [test_local_baseline](modules/test_local_baseline.md) | `sys.path.insert` |
| [test_routing_evidence](modules/test_routing_evidence.md) | `sys.path.insert` |
| [advisory](modules/advisory.md) | `CLI = Path(sys.executable).with_name` |
| [both_databases](modules/both_databases.md) | `both_databases = pytest.mark.parametrize` |
| [support_database](modules/support_database.md) | `TEST_DATABASE_PATTERN = re.compile`, `TEST_RUNTIME_ROLE_PATTERN = re.compile`, `DEFAULT_POSTGRES_HOSTS = frozenset`, `ADMIN_DATABASES = frozenset` |
| [host_names](modules/host_names.md) | `WRITING = re.compile` |
| [legacy_iteration](modules/legacy_iteration.md) | `legacy_iterations = Table` |
| [preloaded_cli](modules/preloaded_cli.md) | `_CONTEXT = multiprocessing.get_context`, `_CONTEXT.set_forkserver_preload` |
| [quota_world](modules/quota_world.md) | `START = datetime.fromisoformat` |
| [routes](modules/routes.md) | `READ_METHODS = frozenset` |
| [test_admin_step_up](modules/test_admin_step_up.md) | `NON_ASCII = 'csrf-é'.encode` |
| [test_agent_admin_read](modules/test_agent_admin_read.md) | `CATALOG_PRINCIPAL_OPERATIONS = _catalog_principal_operations` |
| [test_agent_discovery_report](modules/test_agent_discovery_report.md) | `NOW = datetime.fromisoformat` |
| [test_agent_dispatchability](modules/test_agent_dispatchability.md) | `WORKER_SCOPES = json.dumps`, `PM_SCOPES = json.dumps` |
| [test_agent_key_delivery](modules/test_agent_key_delivery.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module`, `posix_only = pytest.mark.skipif` |
| [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module` |
| [test_agent_rationale](modules/test_agent_rationale.md) | `ROUTES = sorted`, `EXAMPLE = example_payload` |
| [test_agent_rationale_replay](modules/test_agent_rationale_replay.md) | `pytestmark = pytest.mark.usefixtures`, `RECORD = os.environ.get` |
| [test_agent_routing_service](modules/test_agent_routing_service.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md) | `pytestmark = pytest.mark.usefixtures`, `_FIXED_NOW = datetime` |
| [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md) | `sys.path.insert`, `ROLE_GUIDES = sorted` |
| [test_agent_skill_validation_modes](modules/test_agent_skill_validation_modes.md) | `sys.path.insert` |
| [test_agent_team_manifest_codes](modules/test_agent_team_manifest_codes.md) | `CODE_SHAPE = re.compile`, `FIELD_NAMES = frozenset` |
| [test_agent_team_refusal_codes](modules/test_agent_team_refusal_codes.md) | `CODE_SHAPE = re.compile` |
| [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_runtime_identity_settle](modules/test_agent_team_runtime_identity_settle.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_setup](modules/test_agent_team_setup.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md) | `SPEC = importlib.util.spec_from_file_location`, `setup_agent_team = importlib.util.module_from_spec`, `SPEC.loader.exec_module` |
| [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md) | `FIXED_NOW = datetime` |
| [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_backend_lock_files](modules/test_backend_lock_files.md) | `PIN = re.compile` |
| [test_client_address_forwarding](modules/test_client_address_forwarding.md) | `needs_docker = pytest.mark.skipif` |
| [test_command_reason_header](modules/test_command_reason_header.md) | `ENCODED = encode_command_reason` |
| [test_compose_settings_coverage](modules/test_compose_settings_coverage.md) | `ALL = frozenset`, `LOCAL_STACKS = frozenset`, `DEVELOPMENT_STACKS = frozenset`, `INTERPOLATION = re.compile`, `NAMED_VOLUME = re.compile`, `BIND_PROPAGATION = frozenset`, `SHORT_SYNTAX_ITEM = re.compile` |
| [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md) | `FIXTURE = json.loads` |
| [test_delivery_commit_identity](modules/test_delivery_commit_identity.md) | `unidentified = pytest.mark.parametrize` |
| [test_demo_workspace](modules/test_demo_workspace.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_dependency_date_cascade](modules/test_dependency_date_cascade.md) | `PLANNED_START = date`, `LATER_START = date` |
| [test_deployment_record](modules/test_deployment_record.md) | `sys.path.insert`, `ACCEPTANCE_SCRIPT = Path(seed.__file__).with_name` |
| [test_execution_reconciliation](modules/test_execution_reconciliation.md) | `database_engines = pytest.mark.parametrize` |
| [test_github_reads_configuration](modules/test_github_reads_configuration.md) | `REFUSED = pytest.mark.parametrize` |
| [test_github_reconciliation](modules/test_github_reconciliation.md) | `_PULL_OK = FakeGitHub.payload` |
| [test_github_release_publication](modules/test_github_release_publication.md) | `PUBLISHED_AT = datetime` |
| [test_iteration_coordinator](modules/test_iteration_coordinator.md) | `pytestmark = pytest.mark.usefixtures`, `_OWN_READS = pytest.mark.parametrize` |
| [test_iteration_hooks](modules/test_iteration_hooks.md) | `CLI = Path(sys.executable).with_name` |
| [test_iteration_limits](modules/test_iteration_limits.md) | `NOW = datetime`, `DAY = timedelta` |
| [test_iteration_release_target](modules/test_iteration_release_target.md) | `KEY = base64.b64encode(Ed25519PrivateKey.from_private_bytes(bytes([7]) * 32).public_key().public_bytes_raw()).decode` |
| [test_lan_gateway_configuration](modules/test_lan_gateway_configuration.md) | `TEMPLATE_VARIABLE = re.compile` |
| [test_live_attempt_updates](modules/test_live_attempt_updates.md) | `transports = pytest.mark.parametrize`, `pytestmark = pytest.mark.usefixtures`, `OTHER_BRIEF = TaskBrief`, `RACER = ContextVar` |
| [test_llm_service](modules/test_llm_service.md) | `TEMPERATURE_REFUSED = refusal` |
| [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md) | `needs_docker = pytest.mark.skipif` |
| [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md) | `READ_NAME = re.compile` |
| [test_native_connections](modules/test_native_connections.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode` |
| [test_observer_sessions](modules/test_observer_sessions.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode`, `OBSERVER_CAP = timedelta`, `PERSON_CAP = timedelta` |
| [test_plan_checkpoints](modules/test_plan_checkpoints.md) | `READY = dict` |
| [test_pm_harnesses_and_ownership](modules/test_pm_harnesses_and_ownership.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_projectless_agent_writes](modules/test_projectless_agent_writes.md) | `PROJECT_WRITER = frozenset` |
| [test_proxy_query_logs](modules/test_proxy_query_logs.md) | `_SERVER_BLOCK = re.compile`, `_LISTEN = re.compile`, `CONFIGURATIONS = _configurations_to_read`, `_TOKEN = re.compile`, `SAFE_VARIABLES = frozenset`, `_VARIABLE = re.compile` |
| [test_proxy_reason_headers](modules/test_proxy_reason_headers.md) | `VALUE = base64.urlsafe_b64encode(REASON.encode('utf-8')).rstrip(b'=').decode` |
| [test_quota_check_journal](modules/test_quota_check_journal.md) | `EARLIER = json.loads` |
| [test_quota_drift_projection](modules/test_quota_drift_projection.md) | `NOW = datetime`, `RESET = datetime` |
| [test_quota_observation](modules/test_quota_observation.md) | `H = timedelta`, `SECOND = timedelta`, `WEEK = timedelta` |
| [test_quota_planning](modules/test_quota_planning.md) | `NOW = datetime`, `RESETS = datetime`, `WORKER_SCOPES = json.dumps` |
| [test_quota_renewal](modules/test_quota_renewal.md) | `AFTER_LIMIT = at`, `NOON_END = at`, `FILES = json.loads` |
| [test_quota_window_end](modules/test_quota_window_end.md) | `END = at`, `LATER = at`, `DISPLAY = refused` |
| [test_rebaseline_reason_preview](modules/test_rebaseline_reason_preview.md) | `Plan = namedtuple` |
| [test_record_release_deployment](modules/test_record_release_deployment.md) | `sys.path.insert` |
| [test_rehearsal_ownership](modules/test_rehearsal_ownership.md) | `sys.path.insert` |
| [test_release_disconnected_work](modules/test_release_disconnected_work.md) | `pytestmark = pytest.mark.usefixtures`, `STALE = timedelta` |
| [test_review_provenance](modules/test_review_provenance.md) | `database_engines = pytest.mark.parametrize` |
| [test_review_provenance_transports](modules/test_review_provenance_transports.md) | `databases = pytest.mark.parametrize` |
| [test_reviewer_feasibility](modules/test_reviewer_feasibility.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_runner_lifecycle](modules/test_runner_lifecycle.md) | `sys.path.insert`, `example = _load_example`, `SUPPORTED = list`, `OLDER = sorted` |
| [test_saved_view_service](modules/test_saved_view_service.md) | `SEEDED_AT = datetime` |
| [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md) | `TODAY = date`, `NOW = datetime.fromisoformat` |
| [test_subscription_course](modules/test_subscription_course.md) | `NOW = datetime`, `MINUTE = timedelta` |
| [test_subscription_sources](modules/test_subscription_sources.md) | `NOW = datetime` |
| [test_supplier_capacity](modules/test_supplier_capacity.md) | `H = timedelta`, `MIGRATION = importlib.import_module` |
| [test_supplier_cost_limits](modules/test_supplier_cost_limits.md) | `MIGRATION = importlib.import_module` |
| [test_supplier_quota](modules/test_supplier_quota.md) | `NOW = datetime.fromisoformat`, `RESETS = datetime.fromisoformat`, `MIGRATION = importlib.import_module` |
| [test_supplier_run_charges](modules/test_supplier_run_charges.md) | `NOW = datetime.fromisoformat`, `MIGRATION = importlib.import_module` |
| [test_task_model_choice](modules/test_task_model_choice.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_team_pm_dispatch](modules/test_team_pm_dispatch.md) | `DATABASES = pytest.mark.parametrize` |
| [test_team_pm_recovery](modules/test_team_pm_recovery.md) | `DATABASES = pytest.mark.parametrize` |
| [test_team_revision_headers](modules/test_team_revision_headers.md) | `READERS = sorted`, `PREVIEWS = sorted`, `WITH_BODY_CONTEXT = sorted` |
| [test_team_topology_read](modules/test_team_topology_read.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_trusted_local_agent_authority](modules/test_trusted_local_agent_authority.md) | `SCOPES = frozenset`, `AGENT = Authority`, `PERSON = Authority` |
| [test_workflow_vocabulary](modules/test_workflow_vocabulary.md) | `sys.path.insert` |
| [single-page-toolbar](modules/single-page-toolbar.md) | `CALL = Symbol`, `DYNAMIC = Symbol`, `ALL = Symbol`, `WRAPPERS = Set`, `ELEMENT_FACTORIES = Set`, `MUTATING_METHODS = Set`, `PER_ITEM_METHODS = Set`, `exportCache = Map` |
| [check-bundle-budget](modules/check-bundle-budget.md) | `BUDGETS = freeze` |
| [check-query-feedback](modules/check-query-feedback.md) | `HOOK_KINDS = Map`, `defaultBaselinePath = join` |
| [check-query-feedback.test](modules/check-query-feedback.test.md) | `describe` |
| [check-tailwind-classes](modules/check-tailwind-classes.md) | `semanticRoots = Set`, `colorUtilityPrefixes = sort`, `colorUtilitySource = join`, `semanticRootSource = join`, `semanticClassPattern = RegExp`, `legacyClassPattern = RegExp`, `rawPaletteClassPattern = RegExp`, `darkVariantClassPattern = RegExp`, `arbitraryColorClassPattern = RegExp`, `translucentSemanticTextPattern = RegExp`, `globalsCss = readFileSync`, `semanticColorNames = Set` |
| [check-task-selection-layout](modules/check-task-selection-layout.md) | `appUrl = arg`, `pagePath = arg`, `devtoolsUrl = arg`, `shotsDir = arg`, `maxFirstRow = Number`, `log` |
| [find-unread-i18n-keys](modules/find-unread-i18n-keys.md) | `srcRoot = resolve`, `resourceFiles = Set`, `sourceFiles = filesUnder`, `parsed = Map`, `importMaps = Map`, `english = get`, `englishObject = resolveObject`, `translationProperty = find`, `fullKeys = Set`, `keyLocations = Map`, `subtreeKeys = Map`, `flattenResolved`, `usedLiterals = Set`, `dynamicPrefixes = Set`, `dynamicLookups = Map`, `usedSubtrees = Set`, `relevantDynamicPrefixes = sort`, `unmatched = filter`, `sort`, `retiredUnread = filter`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log` |
| [find-unused-exports](modules/find-unused-exports.md) | `srcRoot = resolve`, `scopes = flatMap`, `sourceFiles = filesUnder`, `parsed = Map`, `exports = Map`, `imported = Map`, `selected = sort`, `log`, `log`, `log` |
| [start-demo-server](modules/start-demo-server.md) | `[host, port, launchHeader, launchId, cacheDir, fd] = slice` |
| [App.legacyRoutes.test](modules/App.legacyRoutes.test.md) | `mock`, `mock`, `describe` |
| [App](modules/App.md) | `OverviewPage = lazy`, `LandingPage = lazy`, `PlanPage = lazy`, `PlanSharePage = lazy`, `TeamPage = lazy`, `TasksPage = lazy`, `MyWorkPage = lazy`, `NativeConnectionPage = lazy`, `TriagePage = lazy`, `ProjectsPage = lazy`, `ProjectDetailPage = lazy`, `ProjectReleaseDetailPage = lazy`, `GanttPage = lazy`, `AnalyticsPage = lazy`, `SettingsPage = lazy`, `NotFoundPage = lazy` |
| [UserSessionBadge.test](modules/UserSessionBadge.test.md) | `sessionServiceMock = hoisted`, `mock`, `describe` |
| [AdminLockedSurface.test](modules/AdminLockedSurface.test.md) | `mock`, `describe` |
| [AdminViewIndicator.test](modules/AdminViewIndicator.test.md) | `describe`, `describe` |
| [AgentAdminSession.test](modules/AgentAdminSession.test.md) | `mock`, `describe` |
| [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md) | `sources = glob`, `describe` |
| [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md) | `agentServiceMock = hoisted`, `mock`, `describe` |
| [AssignedAgentsSummary](modules/AssignedAgentsSummary.md) | `KNOWN_PURPOSES = Set`, `KNOWN_STATES = Set` |
| [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md) | `describe` |
| [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md) | `agentServiceMock = hoisted`, `useAgentAccessMock = hoisted`, `mock`, `mock`, `dispatchableRoster = map`, `describe`, `describe` |
| [TaskRoutingPanel](modules/TaskRoutingPanel.md) | `SKILL_CATALOG_READ_SCOPES = Set`, `TEAM_ASSIGNMENT_READ_SCOPES = Set` |
| [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md) | `metrics = hoisted`, `iterationsMock = hoisted`, `projects = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md) | `delivery = hoisted`, `mock`, `mock`, `service = hoisted`, `mock`, `describe` |
| [IterationOutlook.test](modules/IterationOutlook.test.md) | `mock`, `describe` |
| [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md) | `mock`, `beforeEach`, `describe` |
| [InteractiveCalendar.test](modules/InteractiveCalendar.test.md) | `describe`, `describe` |
| [CapacitySection.test](modules/CapacitySection.test.md) | `mock`, `mock`, `mock`, `it`, `capacityApi = hoisted`, `mock`, `mock`, `mock`, `mock`, `it`, `it`, `it` |
| [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md) | `roster = hoisted`, `mock`, `team = hoisted`, `planning = hoisted`, `mock`, `mock`, `beforeEach`, `describe` |
| [QuotaCapacity.test](modules/QuotaCapacity.test.md) | `team = hoisted`, `mock`, `iterations = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |
| [QuotaReading.states.test](modules/QuotaReading.states.test.md) | `beforeEach`, `afterEach`, `describe.each(['en', 'ru'] as const)` |
| [QuotaReading.test](modules/QuotaReading.test.md) | `http = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe` |
| [frontend_src_components_capacity_QuotaReading](modules/frontend_src_components_capacity_QuotaReading.md) | `COMMAND_ACTIONS = Set` |
| [QuotaReviewPanel.test](modules/QuotaReviewPanel.test.md) | `reviewQuota = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it` |
| [TeamForm.test](modules/TeamForm.test.md) | `roster = hoisted`, `mock`, `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [TeamList.test](modules/TeamList.test.md) | `team = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [Button.test](modules/Button.test.md) | `describe` |
| [Button](modules/Button.md) | `Button = forwardRef` |
| [ButtonLink.test](modules/ButtonLink.test.md) | `describe`, `describe` |
| [ButtonLink](modules/ButtonLink.md) | `ButtonLink = forwardRef` |
| [Checkbox](modules/Checkbox.md) | `Checkbox = forwardRef` |
| [DisabledControl.test](modules/DisabledControl.test.md) | `describe` |
| [Input.test](modules/Input.test.md) | `describe` |
| [Input](modules/Input.md) | `Input = forwardRef` |
| [Select.test](modules/Select.test.md) | `describe` |
| [Select](modules/Select.md) | `Select = forwardRef` |
| [Textarea](modules/Textarea.md) | `Textarea = forwardRef` |
| [dialogLayer](modules/dialogLayer.md) | `focusableSelector = join` |
| [formControlLabels.test](modules/formControlLabels.test.md) | `root = resolve`, `LABEL_WRAPPERS = Set`, `it` |
| [iconButtonTooltips.test](modules/iconButtonTooltips.test.md) | `root = resolve`, `it` |
| [ToastProvider.test](modules/ToastProvider.test.md) | `describe` |
| [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md) | `afterEach`, `it`, `it`, `it`, `it` |
| [toast](modules/toast.md) | `ToastContext = createContext` |
| [GanttChart.test](modules/GanttChart.test.md) | `ganttServiceMock = hoisted`, `mock`, `mock`, `mock`, `taskServiceMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md) | `t = bind` |
| [TaskEditDrawer.test](modules/TaskEditDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it` |
| [UnscheduledTasks.test](modules/UnscheduledTasks.test.md) | `it`, `it`, `it`, `it` |
| [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `planningMock = hoisted`, `exportMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [IterationForm.test](modules/IterationForm.test.md) | `planningMock = hoisted`, `mock`, `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `calendarServiceMock = hoisted`, `iterationStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [iterationImportMapping.test](modules/iterationImportMapping.test.md) | `describe` |
| [LabelSelector.test](modules/LabelSelector.test.md) | `labelServiceMock = hoisted`, `mock`, `describe` |
| [AppShell.test](modules/AppShell.test.md) | `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [AppSidebar.test](modules/AppSidebar.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [AppTopNav.test](modules/AppTopNav.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [BareLayout.test](modules/BareLayout.test.md) | `describe` |
| [CommandMenu.test](modules/CommandMenu.test.md) | `lookup = hoisted`, `mock`, `projects = hoisted`, `mock`, `savedViews = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [ContextHelp.test](modules/ContextHelp.test.md) | `describe` |
| [ScopeBar.test](modules/ScopeBar.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [identityBanners.test](modules/identityBanners.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe` |
| [planProgressPlacement.test](modules/planProgressPlacement.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [shellViewport.test](modules/shellViewport.test.md) | `planningSummaryMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe`, `describe` |
| [CapacityIssueList.test](modules/CapacityIssueList.test.md) | `close = hoisted`, `mock`, `describe` |
| [PlanBlockersSection.test](modules/PlanBlockersSection.test.md) | `api = hoisted`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [PlanReturnBar.test](modules/PlanReturnBar.test.md) | `describe` |
| [PlanScheduleSection](modules/PlanScheduleSection.md) | `PLAN_MOVED_CODES = Set` |
| [PlanShareSection.test](modules/PlanShareSection.test.md) | `service = hoisted`, `mock`, `describe` |
| [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md) | `reader = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md) | `describe` |
| [ProjectForm.test](modules/ProjectForm.test.md) | `teamOptions = hoisted`, `mock`, `projects = hoisted`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `beforeEach`, `describe` |
| [ProjectForm](modules/ProjectForm.md) | `projectStatusValues = map`, `projectHealthValues = map` |
| [ProjectIterationsSection.test](modules/ProjectIterationsSection.test.md) | `mock`, `mock`, `describe` |
| [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md) | `it` |
| [ProjectTaskTree.test](modules/ProjectTaskTree.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [ProjectTaskTree](modules/ProjectTaskTree.md) | `t = bind` |
| [RoadmapView.test](modules/RoadmapView.test.md) | `projectServiceMock = hoisted`, `mock`, `describe` |
| [TimeEntriesReport.test](modules/TimeEntriesReport.test.md) | `capability = hoisted`, `mock`, `it` |
| [projectDetailShared](modules/projectDetailShared.md) | `t = bind` |
| [projectStatusStyles.test](modules/projectStatusStyles.test.md) | `describe` |
| [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md) | `requestSourceServiceMock = hoisted`, `mock`, `describe` |
| [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md) | `t = bind` |
| [AdminAccessGate.test](modules/AdminAccessGate.test.md) | `mock`, `describe` |
| [AdminAccessPanel.test](modules/AdminAccessPanel.test.md) | `server = fn`, `describe` |
| [AdminKeyUsagePanel.test](modules/AdminKeyUsagePanel.test.md) | `describe` |
| [AdminMembersPanel.test](modules/AdminMembersPanel.test.md) | `describe` |
| [AgentAccessPanel.test](modules/AgentAccessPanel.test.md) | `agentAccessHookMock = hoisted`, `agentAccessStorageMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [AgentTeamStepList](modules/AgentTeamStepList.md) | `MANIFEST_STEPS = Set` |
| [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md) | `service = hoisted`, `mock`, `later = toISOString`, `describe` |
| [EffortModifierCard.test](modules/EffortModifierCard.test.md) | `describe` |
| [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md) | `adminAccessMock = hoisted`, `emailSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md) | `githubServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md) | `adminAccessMock = hoisted`, `outboundWebhookServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md) | `agentServiceMock = hoisted`, `mock`, `describe` |
| [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md) | `adminAccessMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md) | `adminAccessMock = hoisted`, `schedulingRulesServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SchedulingRulesSettings](modules/SchedulingRulesSettings.md) | `SETTINGS_ROW_ID = Symbol` |
| [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md) | `health = hoisted`, `mock`, `describe` |
| [SettingsUnsavedBar.test](modules/SettingsUnsavedBar.test.md) | `it`, `it`, `it` |
| [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md) | `labelServiceMock = hoisted`, `templateServiceMock = hoisted`, `toastMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md) | `mock`, `it` |
| [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md) | `describe` |
| [settingsFieldLabels.test](modules/settingsFieldLabels.test.md) | `describe` |
| [sharedUnlock](modules/sharedUnlock.md) | `SharedUnlockContext = createContext`, `SettingsReadOnlyContext = createContext` |
| [AcceptedCriteria.test](modules/AcceptedCriteria.test.md) | `describe` |
| [AssigneePicker.test](modules/AssigneePicker.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it` |
| [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md) | `describe`, `describe` |
| [DeliveryDependencies.test](modules/DeliveryDependencies.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md) | `service = hoisted`, `tasks = hoisted`, `mock`, `mock`, `onTaskUpdated = fn`, `beforeEach`, `describe`, `describe` |
| [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md) | `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [KanbanBoard.test](modules/KanbanBoard.test.md) | `dragState = hoisted`, `taskServiceMock = hoisted`, `teamServiceMock = hoisted`, `planningMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [KanbanColumn.test](modules/KanbanColumn.test.md) | `mock`, `mock`, `describe`, `describe`, `describe` |
| [MetricCount.test](modules/MetricCount.test.md) | `service = hoisted`, `mock`, `describe` |
| [OwnerApprovalNotice.test](modules/OwnerApprovalNotice.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md) | `lookup = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it` |
| [PersonCapacity.test](modules/PersonCapacity.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each([
    ['observe', true],
    ['full', false],
] as const)`, `it` |
| [PipelineTaskEvidence](modules/PipelineTaskEvidence.md) | `RUN_STATUSES = Set`, `MODEL_TRUST_STATES = Set` |
| [PipelineView](modules/PipelineView.md) | `HUMAN_GATED_STAGES = Set` |
| [QuickCapture.test](modules/QuickCapture.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it`, `it` |
| [RefusalNextStepNote.test](modules/RefusalNextStepNote.test.md) | `describe`, `describe` |
| [SavedViewDialogs](modules/SavedViewDialogs.md) | `t = bind` |
| [SavedViewsControl](modules/SavedViewsControl.md) | `t = bind` |
| [StoppedWork.test](modules/StoppedWork.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md) | `describe`, `describe` |
| [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md) | `t = bind` |
| [TaskApprovalsPanel.test](modules/TaskApprovalsPanel.test.md) | `service = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe` |
| [TaskBriefEditor.test](modules/TaskBriefEditor.test.md) | `describe` |
| [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskBulkReassign.test](modules/TaskBulkReassign.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskDependencySelector](modules/TaskDependencySelector.md) | `t = bind` |
| [TaskDiscussion.test](modules/TaskDiscussion.test.md) | `service = hoisted`, `mock`, `describe`, `describe` |
| [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md) | `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe` |
| [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `it`, `it.each(['labels', 'brief', 'effort'])`, `it`, `it`, `it`, `it` |
| [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md) | `history = hoisted`, `briefs = hoisted`, `reviews = hoisted`, `mock`, `describe`, `it`, `it`, `it.each([['en', 'Criterion evidence history'], ['ru', 'История подтверждений критериев']])` |
| [TaskFiltersBar.test](modules/TaskFiltersBar.test.md) | `mock`, `mock`, `mock`, `describe` |
| [TaskForm.focusField.test](modules/TaskForm.focusField.test.md) | `api = hoisted`, `mock`, `mock`, `describe` |
| [TaskForm.test](modules/TaskForm.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `describe`, `describe`, `describe` |
| [TaskFormSections.test](modules/TaskFormSections.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskList.labels.test](modules/TaskList.labels.test.md) | `taskServiceMock = hoisted`, `labelServiceMock = hoisted`, `teamServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskList.test](modules/TaskList.test.md) | `taskServiceMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `teamMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [TaskOwnWork.test](modules/TaskOwnWork.test.md) | `mock`, `mock`, `criteria = map`, `describe.each(['en', 'ru'])` |
| [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md) | `mock`, `mock`, `describe` |
| [TaskPostponement.test](modules/TaskPostponement.test.md) | `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReadView.brief.test](modules/TaskReadView.brief.test.md) | `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `it.each(['en', 'ru'])`, `it`, `it.each(['en', 'ru'])`, `it.each([
    ['an open task', task],
    ['a closed task that was not accepted', { ...task, status: 'closed', accepted_at: null, is_accepted: false } as Task],
])` |
| [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `task = fixture`, `other = fixture`, `beforeEach`, `describe` |
| [TaskReadView.test](modules/TaskReadView.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe.each([
    { language: 'en', acceptedLabel: 'Work & review · Accepted', partialCount: 'Work & review · 1 of 2 criteria',
        emptyCount: 'Work & review · 0 of 2 criteria', met: 'Met', gap: 'Accepted without per-criterion evidence',
        implemented: 'Implemented', pending: 'Pending' },
    { language: 'ru', acceptedLabel: 'Работа и проверка · Принято', partialCount: 'Работа и проверка · 1 из 2 критериев',
        emptyCount: 'Работа и проверка · 0 из 2 критериев', met: 'Выполнен', gap: 'Принято без доказательств по критерию',
        implemented: 'Реализовано', pending: 'Не начато' },
])`, `describe`, `describe`, `describe` |
| [TaskReassign.capability.test](modules/TaskReassign.capability.test.md) | `tasks = hoisted`, `scope = hoisted`, `mock`, `mock`, `agents = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskReassign.test](modules/TaskReassign.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe` |
| [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md) | `mock`, `mock`, `describe` |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | `mock`, `mock`, `describe`, `describe`, `BLOCKER_CODES = filter`, `describe` |
| [TaskReviewHistory.test](modules/TaskReviewHistory.test.md) | `mock`, `it` |
| [TaskRow.test](modules/TaskRow.test.md) | `describe`, `describe` |
| [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md) | `service = hoisted`, `iterations = hoisted`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | `taskServiceMock = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `describe`, `describe`, `describe` |
| [TaskTimelinePanel](modules/TaskTimelinePanel.md) | `t = bind`, `LOOPBACK_HOSTS = Set` |
| [TaskWorkPanel.test](modules/TaskWorkPanel.test.md) | `mock`, `mock`, `onNavigate = fn`, `describe`, `it`, `describe`, `describe`, `describe`, `describe`, `it`, `describe` |
| [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md) | `service = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it.each([true, false])`, `it`, `it.each([['observe', true], ['full', false]] as const)` |
| [WaitingWorkNotice.test](modules/WaitingWorkNotice.test.md) | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |
| [WaitingWorkNotice](modules/WaitingWorkNotice.md) | `ACTIONABLE = Set`, `OWN_WORDS = Set` |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [claimExpiry.test](modules/claimExpiry.test.md) | `tasksApi = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `start = parse`, `beforeEach`, `afterEach`, `describe` |
| [deliveryCases.test](modules/deliveryCases.test.md) | `tasksApi = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [deliveryLabels.test](modules/deliveryLabels.test.md) | `tasksApi = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [deliveryReads.test](modules/deliveryReads.test.md) | `tasksApi = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |
| [effortDisplay.test](modules/effortDisplay.test.md) | `mock`, `mock`, `mock`, `afterEach`, `describe.each([
    { language: 'en', half: '0.5d', quarter: '0.25d', third: '1.33d', five: '5d', zero: '0d' },
    { language: 'ru', half: '0,5 д.', quarter: '0,25 д.', third: '1,33 д.', five: '5 д.', zero: '0 д.' },
])`, `describe.each([
    { language: 'en', dayHours: 7.5, typed: '10', hint: '= 1.33 days at 7.5 hours per day' },
    { language: 'ru', dayHours: 7.5, typed: '10', hint: '= 1,33 дн. по 7,5 ч. в день' },
    { language: 'en', dayHours: 8, typed: '2', hint: '= 0.25 days at 8 hours per day' },
    { language: 'ru', dayHours: 8, typed: '2', hint: '= 0,25 дн. по 8 ч. в день' },
    { language: 'ru', dayHours: 8, typed: '0.02', hint: '= <0,01 дн. по 8 ч. в день' },
])` |
| [taskDraftStorage.test](modules/taskDraftStorage.test.md) | `it` |
| [useDraftDismissal.test](modules/useDraftDismissal.test.md) | `it`, `describe`, `it` |
| [useSavedViewManager](modules/useSavedViewManager.md) | `t = bind` |
| [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md) | `PANEL_READS = WeakMap` |
| [AgentManifestWorkflow.failures.test](modules/AgentManifestWorkflow.failures.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe.each(['en', 'ru'] as const)`, `describe`, `describe` |
| [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [AgentModelAdministration.test](modules/AgentModelAdministration.test.md) | `agentAccessMock = hoisted`, `adminAccessMock = hoisted`, `cleanupService = hoisted`, `mock`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [AuditedChangeDialog.test](modules/AuditedChangeDialog.test.md) | `describe.each(['en', 'ru'] as const)` |
| [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md) | `mock`, `mock`, `mock`, `service = mocked`, `teams = mocked`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [ConnectAgentSteps](modules/ConnectAgentSteps.md) | `PAGE_CODES = Set`, `OWN_SENTENCE = Set`, `PLAN_OUT_OF_DATE = Set`, `PACKAGE_ISSUES = Map` |
| [ConnectionSteps.test](modules/ConnectionSteps.test.md) | `catalogMock = hoisted`, `mock`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [IdentityChangeRemedy.test](modules/IdentityChangeRemedy.test.md) | `server = fn`, `describe` |
| [ImportTeamModal.test](modules/ImportTeamModal.test.md) | `roster = hoisted`, `mock`, `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [ModelCardManagement.test](modules/ModelCardManagement.test.md) | `service = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [ModelCardsView.test](modules/ModelCardsView.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [ModelQuotaLinks.test](modules/ModelQuotaLinks.test.md) | `mock`, `it`, `it` |
| [OperatingTeams.test](modules/OperatingTeams.test.md) | `service = hoisted`, `mock`, `describe` |
| [ProfileMergeDialog.test](modules/ProfileMergeDialog.test.md) | `teamServiceMock = hoisted`, `mock`, `describe` |
| [ProfileMergeDialog](modules/ProfileMergeDialog.md) | `KNOWN_CONFLICTS = Set` |
| [QuotaAdministration.test](modules/QuotaAdministration.test.md) | `service = hoisted`, `mock`, `roster = hoisted`, `mock`, `describe`, `describe` |
| [TaskModelPicker.test](modules/TaskModelPicker.test.md) | `tasks = hoisted`, `agent = hoisted`, `mock`, `mock`, `beforeEach`, `describe` |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | `teamServiceMock = hoisted`, `planningMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `apiMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [TeamRequestAdvice.test](modules/TeamRequestAdvice.test.md) | `service = hoisted`, `projects = hoisted`, `mock`, `mock`, `mock`, `beforeAll`, `afterEach`, `describe.each(['en', 'ru'] as const)`, `describe.each(['en', 'ru'] as const)`, `beforeEach`, `CASES = flatMap`, `describe.each(CASES)`, `describe.each(['en', 'ru'] as const)` |
| [TeamRequestRefusals.test](modules/TeamRequestRefusals.test.md) | `service = hoisted`, `projects = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe.each(['en', 'ru'] as const)` |
| [directoryModel.test](modules/directoryModel.test.md) | `NOW = parse`, `describe`, `describe`, `describe` |
| [TriageList.test](modules/TriageList.test.md) | `describe` |
| [triageUtils.test](modules/triageUtils.test.md) | `describe`, `describe` |
| [triageUtils](modules/triageUtils.md) | `t = bind` |
| [triageViewList](modules/triageViewList.md) | `readStarts = WeakMap` |
| [FilterBar.test](modules/FilterBar.test.md) | `describe` |
| [MasterProgress.test](modules/MasterProgress.test.md) | `describe` |
| [OverflowMenu.test](modules/OverflowMenu.test.md) | `describe` |
| [PageLayout.test](modules/PageLayout.test.md) | `describe` |
| [PageToolbar.layout.test](modules/PageToolbar.layout.test.md) | `css = readFileSync`, `describe` |
| [PageToolbar.test](modules/PageToolbar.test.md) | `describe` |
| [ViewSwitch.test](modules/ViewSwitch.test.md) | `describe` |
| [tone.test](modules/tone.test.md) | `describe` |
| [agentDispatch.test](modules/agentDispatch.test.md) | `describe` |
| [connectAgent.test](modules/connectAgent.test.md) | `describe`, `describe`, `describe`, `describe`, `describe` |
| [connectAgent](modules/connectAgent.md) | `runtimeSpellings = Map`, `RESUMABLE = Set` |
| [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md) | `SECRET_FIELDS = Set` |
| [manifestCodes.test](modules/manifestCodes.test.md) | `describe`, `describe`, `describe` |
| [manifestLocations.test](modules/manifestLocations.test.md) | `describe`, `describe`, `describe` |
| [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md) | `describe` |
| [agentTeamSetup_masters](modules/agentTeamSetup_masters.md) | `AGENT_TEAM_STEP_DEFINITIONS = map` |
| [requestFailure.test](modules/requestFailure.test.md) | `describe` |
| [requestFailure](modules/requestFailure.md) | `KIND_ONLY = Set`, `REFUSED_BEFORE_WORK = Set` |
| [runtimeOfMember.test](modules/runtimeOfMember.test.md) | `describe` |
| [statusScopes.test](modules/statusScopes.test.md) | `describe` |
| [useRefocusAfterRefusal.test](modules/useRefocusAfterRefusal.test.md) | `describe` |
| [deliveryState.test](modules/deliveryState.test.md) | `NOW = parse`, `describe.each(RUNTIMES)`, `describe`, `describe` |
| [FirstRunLanding.test](modules/FirstRunLanding.test.md) | `projects = hoisted`, `mock`, `describe` |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | `server = hoisted`, `respond = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe` |
| [GetStartedPanel.test](modules/GetStartedPanel.test.md) | `server = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe` |
| [NextStepEmptyState.test](modules/NextStepEmptyState.test.md) | `progress = hoisted`, `mock`, `afterEach`, `describe` |
| [getStartedVisibility](modules/getStartedVisibility.md) | `useGetStartedVisibility = create` |
| [sampleProject.test](modules/sampleProject.test.md) | `mock`, `mock`, `queryClients = Set`, `beforeEach`, `afterEach`, `describe` |
| [sampleProjectStore](modules/sampleProjectStore.md) | `useSampleProject = create` |
| [setupReturn](modules/setupReturn.md) | `useSetupReturn = create` |
| [AccountMenu.test](modules/AccountMenu.test.md) | `service = hoisted`, `mock`, `team = hoisted`, `mock`, `topBarMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md) | `describe`, `describe` |
| [IdentityProvider.language.test](modules/IdentityProvider.language.test.md) | `service = hoisted`, `mock`, `settingsService = hoisted`, `mock`, `describe`, `describe` |
| [IdentityProvider.test](modules/IdentityProvider.test.md) | `service = hoisted`, `mock`, `describe`, `describe`, `describe` |
| [StepUpPrompt.test](modules/StepUpPrompt.test.md) | `server = fn`, `describe` |
| [accountMenuRow](modules/accountMenuRow.md) | `AccountMenuRowContext = createContext` |
| [identityContext](modules/identityContext.md) | `IdentityContext = createContext` |
| [useReadOnly.test](modules/useReadOnly.test.md) | `describe`, `describe` |
| [mutationFeedback.test](modules/mutationFeedback.test.md) | `describe` |
| [overviewSignals.test](modules/overviewSignals.test.md) | `describe`, `describe`, `describe`, `describe` |
| [overviewSignals](modules/overviewSignals.md) | `DONE_STATUSES = Set` |
| [planningMasters_masters.test](modules/planningMasters_masters.test.md) | `describe` |
| [planCheckpoints.test](modules/planCheckpoints.test.md) | `describe`, `describe` |
| [planProgress.test](modules/planProgress.test.md) | `describe` |
| [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md) | `describe` |
| [planningNavigationInvalidation](modules/planningNavigationInvalidation.md) | `READINESS_INPUT_QUERY_ROOTS = Set` |
| [planningTaskIssues.test](modules/planningTaskIssues.test.md) | `describe`, `describe`, `describe` |
| [scheduleApply.test](modules/scheduleApply.test.md) | `describe`, `describe`, `describe` |
| [scheduleCapacityIssues.test](modules/scheduleCapacityIssues.test.md) | `it` |
| [scheduleCapacityIssues](modules/scheduleCapacityIssues.md) | `ADVISORY_CAPACITY_ISSUE_CODES = Set` |
| [usePlanningReadiness.test](modules/usePlanningReadiness.test.md) | `serviceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [frontend_src_features_quotaReading](modules/frontend_src_features_quotaReading.md) | `asked = WeakMap` |
| [taskViewParams.test](modules/taskViewParams.test.md) | `describe` |
| [backlogScope.test](modules/backlogScope.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [namedIteration.test](modules/namedIteration.test.md) | `describe` |
| [planningLinks.test](modules/planningLinks.test.md) | `iterationServiceMock = hoisted`, `planShareServiceMock = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [planningScope.test](modules/planningScope.test.md) | `serviceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [scopeStore](modules/scopeStore.md) | `migrateLegacyIterationStorage`, `useScopeStore = create<ScopeStore>()` |
| [scopedPages.test](modules/scopedPages.test.md) | `iterationServiceMock = hoisted`, `ganttServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [useScopeLink.test](modules/useScopeLink.test.md) | `describe` |
| [useWorkScope.test](modules/useWorkScope.test.md) | `iterationServiceMock = hoisted`, `mock`, `describe` |
| [workScope.test](modules/workScope.test.md) | `describe`, `describe`, `describe` |
| [taskTransitions.test](modules/taskTransitions.test.md) | `it` |
| [useLiveWindow.test](modules/useLiveWindow.test.md) | `it`, `it.each([0, -1, NaN, undefined])`, `it`, `it`, `it` |
| [workQueryFreshness.test](modules/workQueryFreshness.test.md) | `cases = flatMap`, `it.each(cases)`, `it.each(['plan-assignment', 'plan-schedule-workloads'])` |
| [workQueryFreshness](modules/workQueryFreshness.md) | `WORKSPACE_QUERY_POLICIES = fromEntries` |
| [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md) | `it.each(['hidden', 'disabled', 'unauthorized', 'too-many-pages'])`, `it`, `it`, `it`, `it` |
| [useAdminView.test](modules/useAdminView.test.md) | `describe` |
| [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md) | `describe` |
| [emptyStates.test](modules/emptyStates.test.md) | `describe` |
| [englishNames.test](modules/englishNames.test.md) | `describe` |
| [formatsAndWording.test](modules/formatsAndWording.test.md) | `english = flatten`, `describe` |
| [i18n.test](modules/i18n.test.md) | `describe` |
| [nextStepKinds.test](modules/nextStepKinds.test.md) | `serverKinds = keys`, `describe`, `describe` |
| [planWork.test](modules/planWork.test.md) | `describe` |
| [russianDatePunctuation.test](modules/russianDatePunctuation.test.md) | `russian = fromEntries`, `root = resolve`, `describe` |
| [russianNames.test](modules/russianNames.test.md) | `ALLOWED_STRINGS = Set`, `describe` |
| [seedDisplay.test](modules/seedDisplay.test.md) | `LATIN_WORD_ALLOW_LIST = Set`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [workflowVocabulary.test](modules/workflowVocabulary.test.md) | `describe` |
| [src_main](modules/src_main.md) | `queryClient = QueryClient`, `router = createBrowserRouter`, `render` |
| [CalendarRedirect.test](modules/CalendarRedirect.test.md) | `it` |
| [LegacyRedirect.test](modules/LegacyRedirect.test.md) | `describe` |
| [destinations.test](modules/destinations.test.md) | `describe`, `describe`, `describe`, `describe` |
| [destinations](modules/destinations.md) | `DESTINATIONS = flatMap` |
| [helpContexts.test](modules/helpContexts.test.md) | `describe` |
| [legacyPaths.check.test](modules/legacyPaths.check.test.md) | `describe` |
| [legacyPaths](modules/legacyPaths.md) | `CURRENT_PATHS = Set` |
| [scopeParams.check.test](modules/scopeParams.check.test.md) | `describe`, `describe`, `describe` |
| [workspaces.test](modules/workspaces.test.md) | `describe` |
| [AnalyticsPage.test](modules/AnalyticsPage.test.md) | `metrics = hoisted`, `usage = hoisted`, `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [GanttPage.test](modules/GanttPage.test.md) | `ganttServiceMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `snapshotServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [LandingPage.test](modules/LandingPage.test.md) | `it`, `it` |
| [MyWorkPage.test](modules/MyWorkPage.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it`, `it`, `it`, `it`, `describe`, `describe`, `it.each(['active', 'queued', 'blocked', 'awaiting_review', 'review'])`, `it`, `it.each(['active', 'inbox'])`, `it`, `it`, `it`, `describe` |
| [NativeConnectionPage.test](modules/NativeConnectionPage.test.md) | `service = hoisted`, `mock`, `request = repeat`, `describe`, `describe` |
| [OverviewPage.test](modules/OverviewPage.test.md) | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `useAgentAccessMock = hoisted`, `mock`, `useKeylessReaderMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [PlanIterations.test](modules/PlanIterations.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PlanPage.test](modules/PlanPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe`, `scheduleReady = summary`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [PlanSharePage.test](modules/PlanSharePage.test.md) | `planShareServiceMock = hoisted`, `mock`, `describe` |
| [ProjectDetailPage.test](modules/ProjectDetailPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `it`, `it`, `describe`, `describe` |
| [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `it.each([
    ['closed', [task(1, 'closed'), task(2, 'closed')]],
    ['resolved', [task(1, 'resolved')]],
    ['canceled', [task(1, 'active', 'canceled')]],
    ['superseded', [task(1, 'planned', 'superseded')]],
    ['empty', []],
])`, `it`, `it.each([
    ['en', 1, '1 linked task still needs resolution.'],
    ['en', 2, '2 linked tasks still need resolution.'],
    ['ru', 1, '1 связанная задача ещё требует решения.'],
    ['ru', 2, '2 связанные задачи ещё требуют решения.'],
    ['ru', 5, '5 связанных задач ещё требуют решения.'],
])`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each(['project', 'release'] as const)`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each([['observe', true], ['full', false]] as const)` |
| [ProjectsPage.test](modules/ProjectsPage.test.md) | `projectServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `planningInputServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md) | `api = hoisted`, `mock`, `it`, `it`, `it.each([['observe', true], ['full', false]] as const)` |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | `adminAccessMock = hoisted`, `mock`, `emailMock = hoisted`, `mock`, `healthMock = hoisted`, `mock`, `calendarServiceMock = hoisted`, `planningMock = hoisted`, `mock`, `mock`, `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.test](modules/SettingsPage.test.md) | `themeStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [SettingsPage](modules/SettingsPage.md) | `SETTINGS_SECTIONS = flatMap` |
| [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md) | `{ field, selfLockingField } = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.board.test](modules/TasksPage.board.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.labels.test](modules/TasksPage.labels.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `labelServiceMock = hoisted`, `teamServiceMock = hoisted`, `projectServiceMock = hoisted`, `sessionServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md) | `api = hoisted`, `access = hoisted`, `readerAccess = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.test](modules/TasksPage.test.md) | `iterationServiceMock = hoisted`, `workScopeMock = hoisted`, `savedViewServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `listProps = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `unavailable = assign`, `describe`, `passStyles = Map`, `describe`, `describe` |
| [TeamPage.test](modules/TeamPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [TeamPage.transport.test](modules/TeamPage.transport.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [TriagePage.test](modules/TriagePage.test.md) | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |
| [TriagePage.views.test](modules/TriagePage.views.test.md) | `api = hoisted`, `mock`, `builtIn = view`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [destinationEmptyStates.test](modules/destinationEmptyStates.test.md) | `beforeEach`, `afterEach`, `describe` |
| [agentService.contract.test](modules/agentService.contract.test.md) | `api = hoisted`, `mock`, `contract = loadContract`, `beforeEach`, `digest = repeat`, `describe`, `it`, `describe`, `describe` |
| [agentService.reason.test](modules/agentService.reason.test.md) | `sent = fn`, `describe` |
| [agentService.refusal.test](modules/agentService.refusal.test.md) | `ended = fn`, `describe` |
| [agentService.test](modules/agentService.test.md) | `mock`, `mockedApi = mocked`, `describe` |
| [api.stepUp.test](modules/api.stepUp.test.md) | `server = fn`, `describe`, `describe` |
| [api](modules/api.md) | `removeLegacyAdminApiKey`, `api = create`, `use`, `use` |
| [ganttService.test](modules/ganttService.test.md) | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe` |
| [planningInputService.test](modules/planningInputService.test.md) | `mock`, `beforeEach`, `it`, `it`, `it.each([
    { complete: false }, { resource_id: 8 }, { expected_revisions: { 1: 0 } },
    { expected_revisions: { 1: true } }, { expected_revisions: { '-1': 4 } }, { resource: { id: 8 } },
])` |
| [snapshotVersions.test](modules/snapshotVersions.test.md) | `mock`, `it` |
| [stepUp](modules/stepUp.md) | `listeners = Set` |
| [supplierQuotaService.contract.test](modules/supplierQuotaService.contract.test.md) | `api = hoisted`, `mock`, `contract = loadContract`, `beforeEach`, `describe`, `describe` |
| [taskDependencyVersions.test](modules/taskDependencyVersions.test.md) | `mock`, `it` |
| [teamService.contract.test](modules/teamService.contract.test.md) | `contract = loadContract`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe`, `describe`, `digest = repeat`, `describe` |
| [timeEntryService.test](modules/timeEntryService.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [iterationStore.test](modules/iterationStore.test.md) | `describe`, `describe`, `describe` |
| [iterationStore](modules/iterationStore.md) | `useIterationStore = assign` |
| [themeStore](modules/themeStore.md) | `useThemeStore = create<ThemeState>()` |
| [colorRoles.test](modules/colorRoles.test.md) | `css = readFileSync`, `describe` |
| [planning-masters.test](modules/planning-masters.test.md) | `planningMastersCss = readFileSync`, `agentTeamMasterSource = readFileSync`, `describe`, `describe` |
| [accessibilityInvariants.test](modules/accessibilityInvariants.test.md) | `afterEach`, `describe`, `BARE_ROUTES = Set`, `describe` |
| [apiContract.test](modules/apiContract.test.md) | `describe`, `describe`, `describe`, `describe`, `describe`, `describe.each<ContractName>(['admin-client-contract-v1', 'client-contract-v1'])` |
| [apiContract](modules/apiContract.md) | `BODY_METHODS = Set`, `ENFORCED_KEYWORDS = Set`, `ANNOTATION_KEYWORDS = Set`, `TYPES = Set` |
| [datedText](modules/datedText.md) | `MONTHS = from` |
| [ganttChrome.test](modules/ganttChrome.test.md) | `services = hoisted`, `mock`, `mock`, `it` |
| [lintRules.test](modules/lintRules.test.md) | `eslint = ESLint`, `describe` |
| [pageChrome.test](modules/pageChrome.test.md) | `afterEach`, `describe` |
| [renderWithProviders.test](modules/renderWithProviders.test.md) | `describe` |
| [scopedPageRender.test](modules/scopedPageRender.test.md) | `describe` |
| [setup](modules/setup.md) | `configure`, `afterEach` |
| [taskServiceMock.test](modules/taskServiceMock.test.md) | `mock`, `describe` |
| [agentReason.test](modules/agentReason.test.md) | `describe`, `describe`, `describe` |
| [apiError.personProfile.test](modules/apiError.personProfile.test.md) | `describe` |
| [apiError.reason.test](modules/apiError.reason.test.md) | `describe.each(['en', 'ru'] as const)`, `describe` |
| [apiError.routing.test](modules/apiError.routing.test.md) | `describe` |
| [apiError.test](modules/apiError.test.md) | `describe` |
| [apiError](modules/apiError.md) | `REASON_CODES = Set` |
| [commandReason.test](modules/commandReason.test.md) | `describe` |
| [copyText.test](modules/copyText.test.md) | `describe` |
| [focusLifecycle.test](modules/focusLifecycle.test.md) | `describe` |
| [modelRouting.test](modules/modelRouting.test.md) | `describe` |
| [modelRouting](modules/modelRouting.md) | `ADVANCED_REASON_CODES = Set`, `INDEPENDENT_REASON_CODES = Set`, `STANDARD_REVIEW_REASON_CODES = Set` |
| [refusalSentences](modules/refusalSentences.md) | `WITHOUT_COMMANDS = Set`, `ENDS_WITH_CATCH_UP = Set`, `NAMED_IN_DETAILS = Set`, `SHARED_CODES = Set` |
| [savedViewState.test](modules/savedViewState.test.md) | `describe` |
| [taskFilters.test](modules/taskFilters.test.md) | `describe`, `describe`, `describe`, `describe`, `describe` |
| [teamMemberLabels](modules/teamMemberLabels.md) | `t = bind` |
| [visibleWork.test](modules/visibleWork.test.md) | `it`, `it`, `it` |
| [workNumbers.test](modules/workNumbers.test.md) | `describe` |
| [vitest.config](modules/vitest.config.md) | `workerCap = parseInt` |
| [build_agent_skills](modules/build_agent_skills.md) | `SEMVER_RE = re.compile`, `SKILL_NAME_RE = re.compile`, `COMPATIBILITY_RE = re.compile`, `MARKDOWN_LINK_RE = re.compile`, `URL_RE = re.compile` |
| [build_frontend_image_identity](modules/build_frontend_image_identity.md) | `[artifactRootArg, sourceRevision, outputArg] = slice`, `artifactRoot = resolve`, `output = resolve`, `digest = createHash` |
| [android_web_peer](modules/android_web_peer.md) | `[origin, task, nonce] = slice`, `on`, `on` |
| [apt_runtime](modules/apt_runtime.md) | `UNUSED_RUNNER_HOSTS = frozenset` |
| [browser_managed_work](modules/browser_managed_work.md) | `on`, `on` |
| [browser_performance](modules/browser_performance.md) | `on` |
| [browser_write_readback](modules/browser_write_readback.md) | `on` |
| [check_markdown_links](modules/check_markdown_links.md) | `LINK_PATTERN = re.compile`, `DESTINATION_PATTERN = re.compile`, `FENCE_PATTERN = re.compile`, `ATX_PATTERN = re.compile`, `SETEXT_PATTERN = re.compile`, `TABLE_DELIMITER = re.compile`, `BREAK_PATTERN = re.compile`, `QUOTE_PATTERN = re.compile`, `LIST_PATTERN = re.compile`, `HTML_TAG_LINE = re.compile`, `HTML_HEADING = re.compile`, `HTML_ANCHOR = re.compile`, `REFERENCE_DEFINITION = re.compile`, `INLINE_LITERAL = re.compile` |
| [check_postgresql_documentation](modules/check_postgresql_documentation.md) | `sys.path.insert`, `DOCUMENTS = tuple`, `LINK_PATTERN = re.compile`, `SHELL_FENCE_PATTERN = re.compile`, `LIVE_SQLITE_COPY_PATTERN = re.compile` |
| [classify_change_scope](modules/classify_change_scope.md) | `sys.path.insert`, `CLASSIFIED_EVENTS = frozenset` |
| [run_disposable_checks](modules/run_disposable_checks.md) | `SHARED_FRONTEND_FILES = tuple`, `TEST_FILE = re.compile` |
| [select_backend_tests](modules/select_backend_tests.md) | `WIKI_DIR = PurePosixPath`, `TEST_ROOT = PurePosixPath`, `SHARED_FILES = frozenset`, `SHARED_NAMES = frozenset`, `ROOT_PACKAGES = frozenset`, `GENERIC_NAMES = frozenset`, `_TOKEN = re.compile` |
| [serve_disposable_oidc](modules/serve_disposable_oidc.md) | `url = assert_safe_test_database_url`, `issuer = os.environ.get`, `key = rsa.generate_private_key`, `jwk = json.loads`, `jwk['kid'] = 'disposable-key'`, `app = FastAPI` |
| [test_apt_runtime](modules/test_apt_runtime.md) | `sys.path.insert` |
| [test_check_markdown_links](modules/test_check_markdown_links.md) | `sys.path.insert` |
| [test_ci_runtime](modules/test_ci_runtime.md) | `sys.path.insert` |
| [test_classify_change_scope](modules/test_classify_change_scope.md) | `sys.path.insert` |
| [test_early_signal](modules/test_early_signal.md) | `sys.path.insert` |
| [test_frontend_outside_reads](modules/test_frontend_outside_reads.md) | `sys.path.insert`, `PATH_CALL = re.compile`, `URL_CALL = re.compile`, `LITERAL = re.compile` |
| [test_frontend_parts](modules/test_frontend_parts.md) | `sys.path.insert`, `UNFINISHED = '\n'.join` |
| [test_lane_report](modules/test_lane_report.md) | `sys.path.insert` |
| [test_native_runtimes](modules/test_native_runtimes.md) | `sys.path.insert` |
| [test_run_backend_checks](modules/test_run_backend_checks.md) | `sys.path.insert` |
| [test_select_backend_tests](modules/test_select_backend_tests.md) | `sys.path.insert` |
| [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md) | `sys.path.insert` |
| [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md) | `WIKI_DIRECTORY = Path` |
| [start_demo_workspace](modules/start_demo_workspace.md) | `sys.path.insert` |
| [collect](modules/collect.md) | `sys.path.insert` |
| [compare](modules/compare.md) | `sys.path.insert` |
| [finalize](modules/finalize.md) | `sys.path.insert` |
| [qualify](modules/qualify.md) | `sys.path.insert`, `IMAGE_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `RUN_GATES = frozenset`, `REPORT_GATES = frozenset`, `SHA256_PATTERN = re.compile` |
| [resilience](modules/resilience.md) | `sys.path.insert` |
| [run](modules/run.md) | `sys.path.insert`, `RETRYABLE_STATUSES = frozenset` |
| [seal](modules/seal.md) | `sys.path.insert` |
| [seed](modules/seed.md) | `sys.path.insert` |
| [explorer_cards](modules/explorer_cards.md) | `DEFAULT_CARDS = Path(__file__).with_name` |
| [export_acceptance_artifacts](modules/export_acceptance_artifacts.md) | `sys.path.insert` |
| [record_release_deployment](modules/record_release_deployment.md) | `ENVIRONMENT_PATTERN = re.compile`, `REVISION_PATTERN = re.compile`, `DIGEST_PATTERN = re.compile`, `RECOVERY_POINT_PATTERN = re.compile` |
| [seed_adoption_env](modules/seed_adoption_env.md) | `NAME = re.compile` |

## Factory / wiring

<!-- Heuristic, name-based detection of app-factory / wiring functions. -->

| Function | Kind | Module |
|----------|------|--------|
| `create_agent_assignment` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_model_binding` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_model_catalog_entry` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_project_update` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_model_card` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_iteration` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_milestone` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_profile` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_project` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_task` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_team_member` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_vacation` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_project_backlog_task` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_release_github_link` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_request_source_link` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_task` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_task_github_link` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_task_routing_assessment` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_triage_item` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_mcp_http_app` | factory | [mcp_server](modules/mcp_server.md) |
| `create_mcp_server` | factory | [mcp_server](modules/mcp_server.md) |
| `create_agent_actor` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_assignment` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_project_update` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_task` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_model_binding` | factory | [agent_catalog](modules/agent_catalog.md) |
| `create_agent_model_catalog_entry` | factory | [agent_catalog](modules/agent_catalog.md) |
| `create_model_card` | factory | [agent_catalog](modules/agent_catalog.md) |
| `create_iteration` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_planning_task` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_planning_triage_item` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_profile` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_project` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_project_milestone` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_task_routing_assessment` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_team_member` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_vacation` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_calendar` | factory | [calendars](modules/calendars.md) |
| `create_absence` | factory | [routers_capacity](modules/routers_capacity.md) |
| `create_task_comment` | factory | [routers_discussion](modules/routers_discussion.md) |
| `create_github_status_automation_rule` | factory | [routers_github](modules/routers_github.md) |
| `create_web_intake_item` | factory | [routers_intake](modules/routers_intake.md) |
| `create_iteration` | factory | [iterations](modules/iterations.md) |
| `create_iteration_series` | factory | [iterations](modules/iterations.md) |
| `create_label` | factory | [labels](modules/labels.md) |
| `create_label_group` | factory | [labels](modules/labels.md) |
| `create_team` | factory | [routers_operating_teams](modules/routers_operating_teams.md) |
| `create_outbound_webhook_target` | factory | [outbound_webhooks](modules/outbound_webhooks.md) |
| `create_plan_share` | factory | [plan_shares](modules/plan_shares.md) |
| `create_initiative` | factory | [projects](modules/projects.md) |
| `create_project` | factory | [projects](modules/projects.md) |
| `create_project_milestone` | factory | [projects](modules/projects.md) |
| `create_project_release` | factory | [projects](modules/projects.md) |
| `create_project_update` | factory | [projects](modules/projects.md) |
| `create_request_source_link` | factory | [request_sources](modules/request_sources.md) |
| `create_saved_view` | factory | [saved_views](modules/saved_views.md) |
| `create_supplier_account` | factory | [supplier_accounts](modules/supplier_accounts.md) |
| `create_backlog_task` | factory | [routers_task_domain](modules/routers_task_domain.md) |
| `create_subtask` | factory | [tasks](modules/tasks.md) |
| `create_task` | factory | [tasks](modules/tasks.md) |
| `create_task_external_link` | factory | [tasks](modules/tasks.md) |
| `create_task_github_external_link` | factory | [tasks](modules/tasks.md) |
| `create_team_member` | factory | [routers_team](modules/routers_team.md) |
| `create_team_member_profile` | factory | [routers_team](modules/routers_team.md) |
| `create_team_member_profile_skill` | factory | [routers_team](modules/routers_team.md) |
| `create_template` | factory | [templates](modules/templates.md) |
| `create_entry` | factory | [time_entries](modules/time_entries.md) |
| `create_triage_item` | factory | [routers_triage](modules/routers_triage.md) |
| `setup_exception_handlers` | wiring | [exceptions](modules/exceptions.md) |
| `configure_database` | wiring | [conftest](modules/conftest.md) |
| `create_agent` | factory | [test_agent_admin_read](modules/test_agent_admin_read.md) |
| `create_agent` | factory | [test_agent_admin_session](modules/test_agent_admin_session.md) |
| `setup_request` | wiring | [test_agent_team_removal](modules/test_agent_team_removal.md) |
| `setup_api` | wiring | [test_agent_team_setup](modules/test_agent_team_setup.md) |
| `wire` | wiring | [test_github_reads_configuration](modules/test_github_reads_configuration.md) |
| `create_lanes` | factory | [test_iteration_dispatch](modules/test_iteration_dispatch.md) |
| `setup` | wiring | [test_iteration_publish](modules/test_iteration_publish.md) |
| `create_link` | factory | [test_live_attempt_updates](modules/test_live_attempt_updates.md) |
| `create_empty_project_as_owner` | factory | [test_managed_authority](modules/test_managed_authority.md) |
| `create_project` | factory | [test_pm_harnesses_and_ownership](modules/test_pm_harnesses_and_ownership.md) |
| `setup` | wiring | [test_pm_harnesses_and_ownership](modules/test_pm_harnesses_and_ownership.md) |
| `create_release` | factory | [test_release_deployments](modules/test_release_deployments.md) |
| `setup` | wiring | [test_reviewer_feasibility](modules/test_reviewer_feasibility.md) |
| `create_task` | factory | [test_task_routing_consistency](modules/test_task_routing_consistency.md) |
| `create_actor` | factory | [create_agent_actor](modules/create_agent_actor.md) |

## Notes

This page presents a static dependency projection. Lazy imports, conditional initialization, and runtime side effects can change the effective order.

The authority and command modules are cross-cutting runtime boundaries. Intentional late imports connect the model registry, task services, recovery and identity without treating static cycles as proof of runtime order. The extraction remains bounded; unsupported Kotlin/shell sources and unsupported YAML candidates require direct source evidence.

Task, brief, status and recovery services use deliberate late imports to share command ownership without eager initialization cycles. The triage draft projection invokes the canonical renderer at serialization time. Bounded UI detail remains separate from the full graph used for assigned execution and scheduling.

Recovery models register the task deletion hook; the task recovery helper imports TaskService lazily to reuse command version reservations. This keeps the model-registration side effect explicit without treating static import order as runtime execution order.

Database creation order is explicit in the initial Alembic revision and is separate from this module-import projection. PostgreSQL cyclic foreign keys are installed after all participating tables exist; SQLite creates the inline references without inserting application rows.

Delivery and discussion model imports register flush listeners. The command owner invokes delivery reconciliation and outbox enqueue after flushing and before commit; previews roll back the same work. Outbound dispatch imports the discussion sink lazily, and the sink uses the existing transport error type lazily to avoid eager initialization cycles. Typed transfer references remain present where aggregate constraints forbid staging them as null.

NativeSessionService reuses IdentityService session issuance and the command transaction owner. Native exchange locks the principal before its approving browser session to align with account revocation. The Android session and cookie implementation requires direct platform evidence because Kotlin extraction is unavailable in the configured analyzer.

The browser route registry exposes loader functions. React requests the corresponding page module when a destination is opened, so the static import diagram alone does not describe the browser’s initial bundle.
