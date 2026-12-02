# Load order

Topological module load / startup order and import-time side effects.

## Load order

<!-- Dependency-first order: each module loads after the internal modules it imports. -->

TypeScript binding imports are possible startup constraints: their emission depends on compiler settings. Guaranteed-erased type imports are excluded. This is a static projection, not an emitted-JavaScript execution trace.

1. [agent_contract](modules/agent_contract.md)
2. [agent_key_file](modules/agent_key_file.md)
3. [autonomy_canonical](modules/autonomy_canonical.md)
4. [autonomy___init__](modules/autonomy___init__.md)
5. [loader](modules/loader.md)
6. [postgresql___init__](modules/postgresql___init__.md)
7. [topology](modules/topology.md)
8. [execution_mode](modules/execution_mode.md)
9. [signing](modules/signing.md)
10. [charter](modules/charter.md)
11. [contracts___init__](modules/contracts___init__.md)
12. [evidence](modules/evidence.md)
13. [leases](modules/leases.md)
14. [orchestration](modules/orchestration.md)
15. [preflight](modules/preflight.md)
16. [providers](modules/providers.md)
17. [status](modules/status.md)
18. [handoff](modules/handoff.md)
19. [build_identity](modules/build_identity.md)
20. [autonomy_server_acceptance](modules/autonomy_server_acceptance.md)
21. [acceptance_artifacts](modules/acceptance_artifacts.md)
22. [ci_scope](modules/ci_scope.md)
23. [agent_preflight](modules/agent_preflight.md)
24. [iteration_ci_jobs](modules/iteration_ci_jobs.md)
25. [iteration_ci](modules/iteration_ci.md)
26. [iteration_hook_process](modules/iteration_hook_process.md)
27. [iteration_profiles](modules/iteration_profiles.md)
28. [iteration_hooks](modules/iteration_hooks.md)
29. [iteration_watch](modules/iteration_watch.md)
30. [cli_server_acceptance](modules/cli_server_acceptance.md)
31. [commands](modules/commands.md)
32. [database_config](modules/database_config.md)
33. [config](modules/config.md)
34. [authority](modules/authority.md)
35. [database_migration_manifest](modules/database_migration_manifest.md)
36. [database_migration_cutover](modules/database_migration_cutover.md)
37. [cli_cutover](modules/cli_cutover.md)
38. [database_migration_closeout](modules/database_migration_closeout.md)
39. [cli_closeout](modules/cli_closeout.md)
40. [project_identity](modules/project_identity.md)
41. [allocation_identity](modules/allocation_identity.md)
42. [20260928_0001_initial_schema](modules/20260928_0001_initial_schema.md)
43. [20260930_0002_profile_capacity](modules/20260930_0002_profile_capacity.md)
44. [20260930_0003_delivery_dependencies](modules/20260930_0003_delivery_dependencies.md)
45. [20260930_0004_discussion](modules/20260930_0004_discussion.md)
46. [20261003_0005_native_connections](modules/20261003_0005_native_connections.md)
47. [20261004_0006_delivery_observations](modules/20261004_0006_delivery_observations.md)
48. [20261004_0007_execution_usage](modules/20261004_0007_execution_usage.md)
49. [20261007_0008_time_entries](modules/20261007_0008_time_entries.md)
50. [20261008_0009_project_identity](modules/20261008_0009_project_identity.md)
51. [20261009_0010_allocation_identity](modules/20261009_0010_allocation_identity.md)
52. [20261009_0011_profile_identity](modules/20261009_0011_profile_identity.md)
53. [20261111_0012_session_work_profile](modules/20261111_0012_session_work_profile.md)
54. [20261111_0013_local_comment_authors](modules/20261111_0013_local_comment_authors.md)
55. [20261115_0014_observer_sessions](modules/20261115_0014_observer_sessions.md)
56. [20261116_0015_agdash_link_provider](modules/20261116_0015_agdash_link_provider.md)
57. [20261116_0016_runtime_observations](modules/20261116_0016_runtime_observations.md)
58. [20261116_0017_run_harness_session](modules/20261116_0017_run_harness_session.md)
59. [20261120_0018_review_provenance](modules/20261120_0018_review_provenance.md)
60. [20261121_0019_execution_planning_window](modules/20261121_0019_execution_planning_window.md)
61. [20261121_0020_annual_calendar_coverage](modules/20261121_0020_annual_calendar_coverage.md)
62. [20261124_0021_maintenance_windows](modules/20261124_0021_maintenance_windows.md)
63. [20261124_0022_capacity_adjustments](modules/20261124_0022_capacity_adjustments.md)
64. [20261124_0023_task_replacements](modules/20261124_0023_task_replacements.md)
65. [20261124_0024_delivery_dependency_target_branch](modules/20261124_0024_delivery_dependency_target_branch.md)
66. [20261126_0025_catalog_local_first](modules/20261126_0025_catalog_local_first.md)
67. [20261126_0026_review_record_kind](modules/20261126_0026_review_record_kind.md)
68. [20261126_0027_task_postponements](modules/20261126_0027_task_postponements.md)
69. [20261126_0028_team_runtime_identity](modules/20261126_0028_team_runtime_identity.md)
70. [20261126_0029_catalog_effort](modules/20261126_0029_catalog_effort.md)
71. [20261127_0030_task_supersession](modules/20261127_0030_task_supersession.md)
72. [20261127_0031_routing_qualification_keys](modules/20261127_0031_routing_qualification_keys.md)
73. [20261127_0032_routing_calibration_contracts](modules/20261127_0032_routing_calibration_contracts.md)
74. [20261127_0033_project_routing_conflict_mode](modules/20261127_0033_project_routing_conflict_mode.md)
75. [20261128_0035_github_merge_rule_scope](modules/20261128_0035_github_merge_rule_scope.md)
76. [20261128_0036_reviewed_task_version](modules/20261128_0036_reviewed_task_version.md)
77. [20261202_0036_iteration_closure](modules/20261202_0036_iteration_closure.md)
78. [20261202_0046_task_merge_approvals](modules/20261202_0046_task_merge_approvals.md)
79. [20261202_0047_iteration_merge_policy](modules/20261202_0047_iteration_merge_policy.md)
80. [query_limits](modules/query_limits.md)
81. [refusal_next_steps](modules/refusal_next_steps.md)
82. [runtime_telemetry](modules/runtime_telemetry.md)
83. [database_runtime](modules/database_runtime.md)
84. [app_maintenance](modules/app_maintenance.md)
85. [mutation_versions](modules/mutation_versions.md)
86. [schemas_agent_connect](modules/schemas_agent_connect.md)
87. [schemas_agent_planning](modules/schemas_agent_planning.md)
88. [agent_skill_bundle](modules/agent_skill_bundle.md)
89. [agent_team_setup](modules/agent_team_setup.md)
90. [schemas_autonomy](modules/schemas_autonomy.md)
91. [schemas_common](modules/schemas_common.md)
92. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
93. [delivery_metrics](modules/delivery_metrics.md)
94. [schemas_execution_usage](modules/schemas_execution_usage.md)
95. [import_review](modules/import_review.md)
96. [schemas_intake](modules/schemas_intake.md)
97. [schemas_label](modules/schemas_label.md)
98. [schemas_maintenance](modules/schemas_maintenance.md)
99. [manual_provenance](modules/manual_provenance.md)
100. [schemas_plan_share](modules/schemas_plan_share.md)
101. [planning_inputs](modules/planning_inputs.md)
102. [schemas_calendar](modules/schemas_calendar.md)
103. [schemas_review_evidence](modules/schemas_review_evidence.md)
104. [schemas_saved_view](modules/schemas_saved_view.md)
105. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
106. [schemas_session](modules/schemas_session.md)
107. [snapshot](modules/snapshot.md)
108. [schemas_system_settings](modules/schemas_system_settings.md)
109. [schemas_email_settings](modules/schemas_email_settings.md)
110. [schemas_task_domain](modules/schemas_task_domain.md)
111. [schemas_task_replacement](modules/schemas_task_replacement.md)
112. [task_routing](modules/task_routing.md)
113. [schemas_task_brief](modules/schemas_task_brief.md)
114. [schemas_llm](modules/schemas_llm.md)
115. [schemas_team](modules/schemas_team.md)
116. [schemas_template](modules/schemas_template.md)
117. [schemas_time_entry](modules/schemas_time_entry.md)
118. [time_report](modules/time_report.md)
119. [schemas_work_metrics](modules/schemas_work_metrics.md)
120. [schemas_iteration](modules/schemas_iteration.md)
121. [schemas_project](modules/schemas_project.md)
122. [schemas_release](modules/schemas_release.md)
123. [security](modules/security.md)
124. [server_features](modules/server_features.md)
125. [agent_routing_policy](modules/agent_routing_policy.md)
126. [agent_routing](modules/agent_routing.md)
127. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
128. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
129. [agent_routing_rollout](modules/agent_routing_rollout.md)
130. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
131. [routers_agent_connect](modules/routers_agent_connect.md)
132. [agent_team_credentials](modules/agent_team_credentials.md)
133. [bounded_scope_reads](modules/bounded_scope_reads.md)
134. [import_review_service](modules/import_review_service.md)
135. [language_service](modules/language_service.md)
136. [plan_checkpoints](modules/plan_checkpoints.md)
137. [planning_input_context](modules/planning_input_context.md)
138. [planning_issues](modules/planning_issues.md)
139. [scheduling_rules_service](modules/scheduling_rules_service.md)
140. [upgrade_service](modules/upgrade_service.md)
141. [upgrade](modules/upgrade.md)
142. [settings_read](modules/settings_read.md)
143. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
144. [sql_semantics](modules/sql_semantics.md)
145. [exceptions](modules/exceptions.md)
146. [github_links](modules/github_links.md)
147. [schemas_github](modules/schemas_github.md)
148. [text_similarity](modules/text_similarity.md)
149. [time](modules/time.md)
150. [observability](modules/observability.md)
151. [app_database](modules/app_database.md)
152. [models_autonomy](modules/models_autonomy.md)
153. [models_calendar](modules/models_calendar.md)
154. [models_capacity](modules/models_capacity.md)
155. [models_database_migration](modules/models_database_migration.md)
156. [models_delivery_dependency](modules/models_delivery_dependency.md)
157. [models_discussion](modules/models_discussion.md)
158. [models_execution_usage](modules/models_execution_usage.md)
159. [models_external_link](modules/models_external_link.md)
160. [models_github](modules/models_github.md)
161. [models_identity](modules/models_identity.md)
162. [models_iteration](modules/models_iteration.md)
163. [models_label](modules/models_label.md)
164. [models_maintenance](modules/models_maintenance.md)
165. [native_connection](modules/native_connection.md)
166. [models_outbound_webhook](modules/models_outbound_webhook.md)
167. [models_plan_share](modules/models_plan_share.md)
168. [models_release](modules/models_release.md)
169. [models_project](modules/models_project.md)
170. [models_request_source](modules/models_request_source.md)
171. [models_routing_calibration](modules/models_routing_calibration.md)
172. [models_routing_qualification](modules/models_routing_qualification.md)
173. [models_runtime_observation](modules/models_runtime_observation.md)
174. [models_saved_view](modules/models_saved_view.md)
175. [models_system_settings](modules/models_system_settings.md)
176. [models_task](modules/models_task.md)
177. [recovery](modules/recovery.md)
178. [models_task_brief](modules/models_task_brief.md)
179. [task_merge_approval](modules/task_merge_approval.md)
180. [models_task_postponement](modules/models_task_postponement.md)
181. [models_task_replacement](modules/models_task_replacement.md)
182. [task_status_log](modules/task_status_log.md)
183. [team_member](modules/team_member.md)
184. [models_agent](modules/models_agent.md)
185. [delivery_observation](modules/delivery_observation.md)
186. [task_acceptance](modules/task_acceptance.md)
187. [models_template](modules/models_template.md)
188. [models_time_entry](modules/models_time_entry.md)
189. [models_triage](modules/models_triage.md)
190. [user_session](modules/user_session.md)
191. [models___init__](modules/models___init__.md)
192. [catalog](modules/catalog.md)
193. [database_migration_canonical](modules/database_migration_canonical.md)
194. [source](modules/source.md)
195. [transfer](modules/transfer.md)
196. [cli_database_migration](modules/cli_database_migration.md)
197. [database_migration___init__](modules/database_migration___init__.md)
198. [migrations_env](modules/migrations_env.md)
199. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
200. [calendar_rules](modules/calendar_rules.md)
201. [calendar_service](modules/calendar_service.md)
202. [calendars](modules/calendars.md)
203. [capacity_adjustments](modules/capacity_adjustments.md)
204. [capacity_service](modules/capacity_service.md)
205. [routers_capacity](modules/routers_capacity.md)
206. [delivery_dependency_service](modules/delivery_dependency_service.md)
207. [delivery_merge_gate](modules/delivery_merge_gate.md)
208. [delivery_metrics_service](modules/delivery_metrics_service.md)
209. [dependency_order](modules/dependency_order.md)
210. [discussion_service](modules/discussion_service.md)
211. [execution_planning_window](modules/execution_planning_window.md)
212. [allocation_removal](modules/allocation_removal.md)
213. [identity_service](modules/identity_service.md)
214. [import_planning_service](modules/import_planning_service.md)
215. [iteration_date_move](modules/iteration_date_move.md)
216. [iteration_service](modules/iteration_service.md)
217. [iterations](modules/iterations.md)
218. [label_service](modules/label_service.md)
219. [labels](modules/labels.md)
220. [manual_provenance_service](modules/manual_provenance_service.md)
221. [native_session_service](modules/native_session_service.md)
222. [saved_view_service](modules/saved_view_service.md)
223. [session_service](modules/session_service.md)
224. [http_authority](modules/http_authority.md)
225. [routers_identity](modules/routers_identity.md)
226. [saved_views](modules/saved_views.md)
227. [routers_session](modules/routers_session.md)
228. [task_context_revision_service](modules/task_context_revision_service.md)
229. [task_display_state](modules/task_display_state.md)
230. [task_hierarchy_service](modules/task_hierarchy_service.md)
231. [task_postponement_service](modules/task_postponement_service.md)
232. [task_reactivation_service](modules/task_reactivation_service.md)
233. [task_recovery_service](modules/task_recovery_service.md)
234. [task_review_projection](modules/task_review_projection.md)
235. [task_brief_service](modules/task_brief_service.md)
236. [task_domain_service](modules/task_domain_service.md)
237. [task_replacement_service](modules/task_replacement_service.md)
238. [task_routing_service](modules/task_routing_service.md)
239. [task_timeline_service](modules/task_timeline_service.md)
240. [team_service](modules/team_service.md)
241. [routers_team](modules/routers_team.md)
242. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
243. [snapshot_service](modules/snapshot_service.md)
244. [plan_share_service](modules/plan_share_service.md)
245. [plan_shares](modules/plan_shares.md)
246. [template_service](modules/template_service.md)
247. [templates](modules/templates.md)
248. [time_entry_service](modules/time_entry_service.md)
249. [time_report_service](modules/time_report_service.md)
250. [services_work_metrics](modules/services_work_metrics.md)
251. [capacity_transfers](modules/capacity_transfers.md)
252. [import_parser](modules/import_parser.md)
253. [url_policy](modules/url_policy.md)
254. [schemas_external_link](modules/schemas_external_link.md)
255. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
256. [schemas_request_source](modules/schemas_request_source.md)
257. [review_provenance](modules/review_provenance.md)
258. [system_settings_service](modules/system_settings_service.md)
259. [routers_system_settings](modules/routers_system_settings.md)
260. [email_settings_service](modules/email_settings_service.md)
261. [routers_email_settings](modules/routers_email_settings.md)
262. [notification_service](modules/notification_service.md)
263. [outbound_webhook_service](modules/outbound_webhook_service.md)
264. [worker](modules/worker.md)
265. [outbound_webhooks](modules/outbound_webhooks.md)
266. [external_link_service](modules/external_link_service.md)
267. [github_status_service](modules/github_status_service.md)
268. [github_reconciliation_service](modules/github_reconciliation_service.md)
269. [request_source_service](modules/request_source_service.md)
270. [request_sources](modules/request_sources.md)
271. [project_service](modules/project_service.md)
272. [task_status_service](modules/task_status_service.md)
273. [source_link_policy](modules/source_link_policy.md)
274. [schemas_task](modules/schemas_task.md)
275. [schemas_gantt](modules/schemas_gantt.md)
276. [schemas_task_postponement](modules/schemas_task_postponement.md)
277. [task_detail](modules/task_detail.md)
278. [schemas_triage](modules/schemas_triage.md)
279. [schemas___init__](modules/schemas___init__.md)
280. [schemas_agent](modules/schemas_agent.md)
281. [agent_run_read](modules/agent_run_read.md)
282. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
283. [agent_readiness](modules/agent_readiness.md)
284. [llm_service](modules/llm_service.md)
285. [merge_approval_service](modules/merge_approval_service.md)
286. [runtime_observation_service](modules/runtime_observation_service.md)
287. [task_detail_service](modules/task_detail_service.md)
288. [task_import_service](modules/task_import_service.md)
289. [task_service](modules/task_service.md)
290. [export](modules/export.md)
291. [snapshots](modules/snapshots.md)
292. [agent_routing_observability](modules/agent_routing_observability.md)
293. [agent_service](modules/agent_service.md)
294. [iteration_publish](modules/iteration_publish.md)
295. [iteration_dispatch](modules/iteration_dispatch.md)
296. [iteration_release](modules/iteration_release.md)
297. [iteration_review](modules/iteration_review.md)
298. [iteration_supervisor](modules/iteration_supervisor.md)
299. [agent_skill_bundles](modules/agent_skill_bundles.md)
300. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
301. [agent_routing_service](modules/agent_routing_service.md)
302. [agent_team_setup_service](modules/agent_team_setup_service.md)
303. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
304. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
305. [execution_reconciliation](modules/execution_reconciliation.md)
306. [execution_usage_service](modules/execution_usage_service.md)
307. [routers_task_domain](modules/routers_task_domain.md)
308. [delivery_dependencies](modules/delivery_dependencies.md)
309. [routers_discussion](modules/routers_discussion.md)
310. [time_entries](modules/time_entries.md)
311. [agent_run_read_service](modules/agent_run_read_service.md)
312. [github_status_automation_service](modules/github_status_automation_service.md)
313. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
314. [maintenance_window_service](modules/maintenance_window_service.md)
315. [maintenance_windows](modules/maintenance_windows.md)
316. [release_service](modules/release_service.md)
317. [projects](modules/projects.md)
318. [services_review_evidence](modules/services_review_evidence.md)
319. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
320. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
321. [scheduler_service](modules/scheduler_service.md)
322. [routers_gantt](modules/routers_gantt.md)
323. [routers_llm](modules/routers_llm.md)
324. [agent_planning_service](modules/agent_planning_service.md)
325. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
326. [retained_planning_output](modules/retained_planning_output.md)
327. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
328. [tasks](modules/tasks.md)
329. [triage_service](modules/triage_service.md)
330. [routers_triage](modules/routers_triage.md)
331. [agent_work_service](modules/agent_work_service.md)
332. [mcp_agent_tools](modules/mcp_agent_tools.md)
333. [mcp_server](modules/mcp_server.md)
334. [routers_agent](modules/routers_agent.md)
335. [routers_agent_planning](modules/routers_agent_planning.md)
336. [agent_catalog](modules/agent_catalog.md)
337. [github_webhook_service](modules/github_webhook_service.md)
338. [routers_github](modules/routers_github.md)
339. [web_intake_service](modules/web_intake_service.md)
340. [routers_intake](modules/routers_intake.md)
341. [app_main](modules/app_main.md)
342. [routers___init__](modules/routers___init__.md)
343. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
344. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
345. [test_server_acceptance](modules/test_server_acceptance.md)
346. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
347. [test_work_package_service](modules/test_work_package_service.md)
348. [test_database_configuration](modules/test_database_configuration.md)
349. [test_deployment_topology](modules/test_deployment_topology.md)
350. [test_observability](modules/test_observability.md)
351. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
352. [test_query_boundaries](modules/test_query_boundaries.md)
353. [test_runtime_policy](modules/test_runtime_policy.md)
354. [test_schema_behavior](modules/test_schema_behavior.md)
355. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
356. [test_cutover_evidence](modules/test_cutover_evidence.md)
357. [test_documentation_boundary](modules/test_documentation_boundary.md)
358. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
359. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
360. [test_source_preflight](modules/test_source_preflight.md)
361. [test_transfer_catalog](modules/test_transfer_catalog.md)
362. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
363. [0001_wave0_probe](modules/0001_wave0_probe.md)
364. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
365. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
366. [test_initial_schema](modules/test_initial_schema.md)
367. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
368. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
369. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
370. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
371. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
372. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
373. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
374. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
375. [test_android_cleanup](modules/test_android_cleanup.md)
376. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
377. [test_load_tooling](modules/test_load_tooling.md)
378. [test_local_baseline](modules/test_local_baseline.md)
379. [test_routing_evidence](modules/test_routing_evidence.md)
380. [support_database](modules/support_database.md)
381. [database_shards](modules/database_shards.md)
382. [delivery](modules/delivery.md)
383. [factories](modules/factories.md)
384. [faults](modules/faults.md)
385. [iteration_cli_child](modules/iteration_cli_child.md)
386. [legacy_iteration](modules/legacy_iteration.md)
387. [test_allocation_identity](modules/test_allocation_identity.md)
388. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
389. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
390. [test_profile_identity](modules/test_profile_identity.md)
391. [merge](modules/merge.md)
392. [runtime_peer](modules/runtime_peer.md)
393. [schema](modules/schema.md)
394. [support___init__](modules/support___init__.md)
395. [conftest](modules/conftest.md)
396. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
397. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
398. [test_project_identity](modules/test_project_identity.md)
399. [test_project_identity_scope](modules/test_project_identity_scope.md)
400. [test_populated_history_migration](modules/test_populated_history_migration.md)
401. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
402. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
403. [transactions](modules/transactions.md)
404. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
405. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
406. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
407. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
408. [test_agent_routing_data](modules/test_agent_routing_data.md)
409. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
410. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
411. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
412. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
413. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
414. [test_agent_routing_service](modules/test_agent_routing_service.md)
415. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
416. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
417. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
418. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
419. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
420. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
421. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
422. [test_authority_migrations](modules/test_authority_migrations.md)
423. [test_capacity_contract](modules/test_capacity_contract.md)
424. [test_client_contract](modules/test_client_contract.md)
425. [test_database_harness](modules/test_database_harness.md)
426. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
427. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
428. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
429. [test_agent_team_setup](modules/test_agent_team_setup.md)
430. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
431. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
432. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
433. [test_analytics_scopes](modules/test_analytics_scopes.md)
434. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
435. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
436. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
437. [test_deployment_configuration](modules/test_deployment_configuration.md)
438. [test_deployment_record](modules/test_deployment_record.md)
439. [test_effective_deferral](modules/test_effective_deferral.md)
440. [test_execution_usage](modules/test_execution_usage.md)
441. [test_execution_working_dates](modules/test_execution_working_dates.md)
442. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
443. [test_github_reconciliation](modules/test_github_reconciliation.md)
444. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
445. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
446. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
447. [test_intake_source_link](modules/test_intake_source_link.md)
448. [test_iteration_hooks](modules/test_iteration_hooks.md)
449. [test_iteration_profiles](modules/test_iteration_profiles.md)
450. [test_iteration_publish](modules/test_iteration_publish.md)
451. [test_iteration_release](modules/test_iteration_release.md)
452. [test_iteration_review](modules/test_iteration_review.md)
453. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
454. [test_iteration_supervisor_prerequisites](modules/test_iteration_supervisor_prerequisites.md)
455. [test_iteration_watch](modules/test_iteration_watch.md)
456. [test_managed_authority](modules/test_managed_authority.md)
457. [test_allocation_recovery](modules/test_allocation_recovery.md)
458. [test_assignment_paging](modules/test_assignment_paging.md)
459. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
460. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
461. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
462. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
463. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
464. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
465. [test_metric_matches](modules/test_metric_matches.md)
466. [test_mobile_contract](modules/test_mobile_contract.md)
467. [test_mutation_versions](modules/test_mutation_versions.md)
468. [test_native_connections](modules/test_native_connections.md)
469. [test_observer_sessions](modules/test_observer_sessions.md)
470. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
471. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
472. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
473. [test_person_run_reads](modules/test_person_run_reads.md)
474. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
475. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
476. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
477. [test_plan_shares](modules/test_plan_shares.md)
478. [test_planning_input_context](modules/test_planning_input_context.md)
479. [test_planning_issues](modules/test_planning_issues.md)
480. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
481. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
482. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
483. [test_process_roles](modules/test_process_roles.md)
484. [test_profile_capacity](modules/test_profile_capacity.md)
485. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
486. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
487. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
488. [test_project_review_policy](modules/test_project_review_policy.md)
489. [test_project_working_timezone](modules/test_project_working_timezone.md)
490. [test_readiness_detail](modules/test_readiness_detail.md)
491. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
492. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
493. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
494. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
495. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
496. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
497. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
498. [test_runtime_observations](modules/test_runtime_observations.md)
499. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
500. [test_saved_view_service](modules/test_saved_view_service.md)
501. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
502. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
503. [test_iteration_dispatch_merge_prerequisites](modules/test_iteration_dispatch_merge_prerequisites.md)
504. [test_maintenance_window](modules/test_maintenance_window.md)
505. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
506. [test_schedule_working_date](modules/test_schedule_working_date.md)
507. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
508. [test_server_features](modules/test_server_features.md)
509. [test_settings_read_access](modules/test_settings_read_access.md)
510. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
511. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
512. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
513. [test_task_domain](modules/test_task_domain.md)
514. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
515. [test_delivery_metrics](modules/test_delivery_metrics.md)
516. [test_human_work_queries](modules/test_human_work_queries.md)
517. [test_task_discussion](modules/test_task_discussion.md)
518. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
519. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
520. [test_task_pagination](modules/test_task_pagination.md)
521. [test_task_postponement](modules/test_task_postponement.md)
522. [test_planning_read_models](modules/test_planning_read_models.md)
523. [test_task_reactivation](modules/test_task_reactivation.md)
524. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
525. [test_task_supersession](modules/test_task_supersession.md)
526. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
527. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
528. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
529. [test_review_provenance](modules/test_review_provenance.md)
530. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
531. [test_capacity_transfers](modules/test_capacity_transfers.md)
532. [test_current_workload_transport](modules/test_current_workload_transport.md)
533. [test_iteration_date_move](modules/test_iteration_date_move.md)
534. [test_iteration_closure](modules/test_iteration_closure.md)
535. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
536. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
537. [test_routing_preview_size](modules/test_routing_preview_size.md)
538. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
539. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
540. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
541. [test_release_disconnected_work](modules/test_release_disconnected_work.md)
542. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
543. [test_delivery_merge_gate](modules/test_delivery_merge_gate.md)
544. [test_execution_planning_window](modules/test_execution_planning_window.md)
545. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
546. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
547. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
548. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
549. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
550. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
551. [test_release_review_verdicts](modules/test_release_review_verdicts.md)
552. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
553. [test_strict_delivery_evidence](modules/test_strict_delivery_evidence.md)
554. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
555. [test_task_replacement](modules/test_task_replacement.md)
556. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
557. [test_team_topology_read](modules/test_team_topology_read.md)
558. [test_terminal_task_states](modules/test_terminal_task_states.md)
559. [test_time_entries](modules/test_time_entries.md)
560. [test_time_reports](modules/test_time_reports.md)
561. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
562. [test_unused_allocation](modules/test_unused_allocation.md)
563. [test_verification_preview_history](modules/test_verification_preview_history.md)
564. [test_verifier_presence](modules/test_verifier_presence.md)
565. [test_work_correctness](modules/test_work_correctness.md)
566. [test_work_delivery_links](modules/test_work_delivery_links.md)
567. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
568. [single-page-toolbar](modules/single-page-toolbar.md)
569. [eslint.config](modules/eslint.config.md)
570. [check-bundle-budget](modules/check-bundle-budget.md)
571. [check-query-feedback](modules/check-query-feedback.md)
572. [check-tailwind-classes](modules/check-tailwind-classes.md)
573. [check-task-selection-layout](modules/check-task-selection-layout.md)
574. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
575. [find-unused-exports](modules/find-unused-exports.md)
576. [Checkbox](modules/Checkbox.md)
577. [CollapsibleSection](modules/CollapsibleSection.md)
578. [DisabledReason](modules/DisabledReason.md)
579. [Input](modules/Input.md)
580. [Input.test](modules/Input.test.md)
581. [Select](modules/Select.md)
582. [Textarea](modules/Textarea.md)
583. [buttonStyles](modules/buttonStyles.md)
584. [Button](modules/Button.md)
585. [Button.test](modules/Button.test.md)
586. [ButtonLink](modules/ButtonLink.md)
587. [ButtonLink.test](modules/ButtonLink.test.md)
588. [dialogLayer](modules/dialogLayer.md)
589. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
590. [Modal](modules/Modal.md)
591. [ConfirmDialog](modules/ConfirmDialog.md)
592. [formControlLabels.test](modules/formControlLabels.test.md)
593. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
594. [leaveGuardBypass](modules/leaveGuardBypass.md)
595. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
596. [useConfirmDialog](modules/useConfirmDialog.md)
597. [LiveWindowStatus](modules/LiveWindowStatus.md)
598. [WorkFreshness](modules/WorkFreshness.md)
599. [toast](modules/toast.md)
600. [ToastProvider](modules/ToastProvider.md)
601. [ToastProvider.test](modules/ToastProvider.test.md)
602. [unscheduledReason](modules/unscheduledReason.md)
603. [UnscheduledTasks](modules/UnscheduledTasks.md)
604. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
605. [LabelChip](modules/LabelChip.md)
606. [BrandMark](modules/BrandMark.md)
607. [ScopePicker](modules/ScopePicker.md)
608. [commandMenuEvents](modules/commandMenuEvents.md)
609. [setupGuideEvents](modules/setupGuideEvents.md)
610. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
611. [projectPortfolio](modules/projectPortfolio.md)
612. [AccessKeysSummary](modules/AccessKeysSummary.md)
613. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
614. [ConstraintsPanel](modules/ConstraintsPanel.md)
615. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
616. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
617. [WithheldValuesNote](modules/WithheldValuesNote.md)
618. [protectedQueryKeys](modules/protectedQueryKeys.md)
619. [settingsFieldLabels](modules/settingsFieldLabels.md)
620. [sharedUnlock](modules/sharedUnlock.md)
621. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
622. [AssigneeSelect](modules/AssigneeSelect.md)
623. [claimTime](modules/claimTime.md)
624. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
625. [SortableTaskItem](modules/SortableTaskItem.md)
626. [TaskCreateSections](modules/TaskCreateSections.md)
627. [TaskViewOptions](modules/TaskViewOptions.md)
628. [taskDraftStorage](modules/taskDraftStorage.md)
629. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
630. [taskRowValues](modules/taskRowValues.md)
631. [taskViewSession](modules/taskViewSession.md)
632. [useDraftDismissal](modules/useDraftDismissal.md)
633. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
634. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
635. [useTaskSelection](modules/useTaskSelection.md)
636. [ModelBindings](modules/ModelBindings.md)
637. [directoryModel](modules/directoryModel.md)
638. [directoryModel.test](modules/directoryModel.test.md)
639. [FilterBar](modules/FilterBar.md)
640. [InlineEmptyState](modules/InlineEmptyState.md)
641. [MasterProgress](modules/MasterProgress.md)
642. [MasterProgress.test](modules/MasterProgress.test.md)
643. [OverflowMenu](modules/OverflowMenu.md)
644. [PageLayout](modules/PageLayout.md)
645. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
646. [PageToolbar](modules/PageToolbar.md)
647. [PageToolbar.test](modules/PageToolbar.test.md)
648. [SectionCard](modules/SectionCard.md)
649. [SegmentedControl](modules/SegmentedControl.md)
650. [Select.test](modules/Select.test.md)
651. [SlideOverDrawer](modules/SlideOverDrawer.md)
652. [StickyRail](modules/StickyRail.md)
653. [ViewSwitch](modules/ViewSwitch.md)
654. [index](modules/index.md)
655. [tone](modules/tone.md)
656. [projectStatusStyles](modules/projectStatusStyles.md)
657. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
658. [Pill](modules/Pill.md)
659. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
660. [tone.test](modules/tone.test.md)
661. [agentDispatch](modules/agentDispatch.md)
662. [taskRowParts](modules/taskRowParts.md)
663. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
664. [connectAgent](modules/connectAgent.md)
665. [manifestLocations](modules/manifestLocations.md)
666. [manifestLocations.test](modules/manifestLocations.test.md)
667. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
668. [AgentTeamStepList](modules/AgentTeamStepList.md)
669. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
670. [statusScopes](modules/statusScopes.md)
671. [statusScopes.test](modules/statusScopes.test.md)
672. [firstRunSteps](modules/firstRunSteps.md)
673. [getStartedVisibility](modules/getStartedVisibility.md)
674. [sampleProject.fixture](modules/sampleProject.fixture.md)
675. [sampleProjectStore](modules/sampleProjectStore.md)
676. [setupReturn](modules/setupReturn.md)
677. [accountMenuRow](modules/accountMenuRow.md)
678. [credentialRemount](modules/credentialRemount.md)
679. [identityContext](modules/identityContext.md)
680. [useProjectEditAccess](modules/useProjectEditAccess.md)
681. [mutationFeedback](modules/mutationFeedback.md)
682. [overviewTaskThread](modules/overviewTaskThread.md)
683. [planningMasters_masters](modules/planningMasters_masters.md)
684. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
685. [planningReturn](modules/planningReturn.md)
686. [planCheckpoints](modules/planCheckpoints.md)
687. [planCheckpoints.test](modules/planCheckpoints.test.md)
688. [planningTaskIssues](modules/planningTaskIssues.md)
689. [atRiskReasons](modules/atRiskReasons.md)
690. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
691. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
692. [scheduleEvidence](modules/scheduleEvidence.md)
693. [useIterationPanels](modules/useIterationPanels.md)
694. [scopeStore](modules/scopeStore.md)
695. [taskTransitions](modules/taskTransitions.md)
696. [taskTransitions.test](modules/taskTransitions.test.md)
697. [useLiveWindow](modules/useLiveWindow.md)
698. [workQueryFreshness](modules/workQueryFreshness.md)
699. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
700. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
701. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
702. [emptyStates](modules/emptyStates.md)
703. [emptyStates.test](modules/emptyStates.test.md)
704. [firstRun](modules/firstRun.md)
705. [landing.en](modules/landing.en.md)
706. [landing.ru](modules/landing.ru.md)
707. [literals.ru](modules/literals.ru.md)
708. [pagination](modules/pagination.md)
709. [plan.ru](modules/plan.ru.md)
710. [planSchedule](modules/planSchedule.md)
711. [planWork](modules/planWork.md)
712. [planningInputMessages](modules/planningInputMessages.md)
713. [surfaces.ru](modules/surfaces.ru.md)
714. [teamwork.en](modules/teamwork.en.md)
715. [teamwork.ru](modules/teamwork.ru.md)
716. [timeEntries](modules/timeEntries.md)
717. [resources.en](modules/resources.en.md)
718. [agentDispatch.test](modules/agentDispatch.test.md)
719. [englishNames.test](modules/englishNames.test.md)
720. [i18n](modules/i18n.md)
721. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
722. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
723. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
724. [triageUtils](modules/triageUtils.md)
725. [StatusPill](modules/StatusPill.md)
726. [TriageToolbar](modules/TriageToolbar.md)
727. [dateLocale](modules/dateLocale.md)
728. [InteractiveCalendar](modules/InteractiveCalendar.md)
729. [formatsAndWording.test](modules/formatsAndWording.test.md)
730. [planWork.test](modules/planWork.test.md)
731. [resources.ru](modules/resources.ru.md)
732. [i18n.test](modules/i18n.test.md)
733. [russianNames.test](modules/russianNames.test.md)
734. [schedulingDisplay](modules/schedulingDisplay.md)
735. [seedDisplay](modules/seedDisplay.md)
736. [SavedViewsControl](modules/SavedViewsControl.md)
737. [seedDisplay.test](modules/seedDisplay.test.md)
738. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
739. [destinations](modules/destinations.md)
740. [legacyPaths](modules/legacyPaths.md)
741. [LegacyRedirect](modules/LegacyRedirect.md)
742. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
743. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
744. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
745. [routeModules](modules/routeModules.md)
746. [DocumentMetadata](modules/DocumentMetadata.md)
747. [destinations.test](modules/destinations.test.md)
748. [helpContexts](modules/helpContexts.md)
749. [helpContexts.test](modules/helpContexts.test.md)
750. [scopeParams](modules/scopeParams.md)
751. [namedIteration](modules/namedIteration.md)
752. [namedIteration.test](modules/namedIteration.test.md)
753. [workScope](modules/workScope.md)
754. [useScopeLink](modules/useScopeLink.md)
755. [Breadcrumbs](modules/Breadcrumbs.md)
756. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
757. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
758. [PlanReturnBar](modules/PlanReturnBar.md)
759. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
760. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
761. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
762. [SetupReturnBar](modules/SetupReturnBar.md)
763. [useScopeLink.test](modules/useScopeLink.test.md)
764. [workScope.test](modules/workScope.test.md)
765. [scopeParams.check.test](modules/scopeParams.check.test.md)
766. [workspaces](modules/workspaces.md)
767. [workspaces.test](modules/workspaces.test.md)
768. [LandingPage](modules/LandingPage.md)
769. [NotFoundPage](modules/NotFoundPage.md)
770. [healthService](modules/healthService.md)
771. [SystemHealthPanel](modules/SystemHealthPanel.md)
772. [iterationStore](modules/iterationStore.md)
773. [iterationStore.test](modules/iterationStore.test.md)
774. [themeStore](modules/themeStore.md)
775. [BareLayout](modules/BareLayout.md)
776. [colorRoles.test](modules/colorRoles.test.md)
777. [planning-masters.test](modules/planning-masters.test.md)
778. [accessibilityInvariants](modules/accessibilityInvariants.md)
779. [modelAwareRouting](modules/modelAwareRouting.md)
780. [taskDetail](modules/taskDetail.md)
781. [lintRules.test](modules/lintRules.test.md)
782. [pageChrome](modules/pageChrome.md)
783. [renderWithProviders](modules/renderWithProviders.md)
784. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
785. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
786. [BareLayout.test](modules/BareLayout.test.md)
787. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
788. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
789. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
790. [FilterBar.test](modules/FilterBar.test.md)
791. [OverflowMenu.test](modules/OverflowMenu.test.md)
792. [PageLayout.test](modules/PageLayout.test.md)
793. [ViewSwitch.test](modules/ViewSwitch.test.md)
794. [LandingPage.test](modules/LandingPage.test.md)
795. [renderWithProviders.test](modules/renderWithProviders.test.md)
796. [routeRegistry](modules/routeRegistry.md)
797. [setup](modules/setup.md)
798. [types_agent](modules/types_agent.md)
799. [analyticsScope](modules/analyticsScope.md)
800. [types_calendar](modules/types_calendar.md)
801. [deliveryMetrics](modules/deliveryMetrics.md)
802. [emailSettings](modules/emailSettings.md)
803. [executionUsage](modules/executionUsage.md)
804. [types_gantt](modules/types_gantt.md)
805. [types_github](modules/types_github.md)
806. [types_iteration](modules/types_iteration.md)
807. [types_label](modules/types_label.md)
808. [outboundWebhook](modules/outboundWebhook.md)
809. [types_project](modules/types_project.md)
810. [types_release](modules/types_release.md)
811. [requestSource](modules/requestSource.md)
812. [savedView](modules/savedView.md)
813. [schedulingRules](modules/schedulingRules.md)
814. [EffortModifierCard](modules/EffortModifierCard.md)
815. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
816. [SchedulingPassCard](modules/SchedulingPassCard.md)
817. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
818. [systemSettings](modules/systemSettings.md)
819. [types_task](modules/types_task.md)
820. [types_team](modules/types_team.md)
821. [types_template](modules/types_template.md)
822. [types_triage](modules/types_triage.md)
823. [workMetrics](modules/workMetrics.md)
824. [agentAccess](modules/agentAccess.md)
825. [useAgentAccess](modules/useAgentAccess.md)
826. [apiError](modules/apiError.md)
827. [QueryState](modules/QueryState.md)
828. [taskEditorContract](modules/taskEditorContract.md)
829. [TaskBriefEditor](modules/TaskBriefEditor.md)
830. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
831. [TriageDraftPreview](modules/TriageDraftPreview.md)
832. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
833. [mutationFeedback.test](modules/mutationFeedback.test.md)
834. [adminAccess](modules/adminAccess.md)
835. [OperatorIdentityNotice](modules/OperatorIdentityNotice.md)
836. [useAdminAccess](modules/useAdminAccess.md)
837. [api](modules/api.md)
838. [identityService](modules/identityService.md)
839. [NativeConnectionPage](modules/NativeConnectionPage.md)
840. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
841. [adminAccessService](modules/adminAccessService.md)
842. [AdminAccessPanel](modules/AdminAccessPanel.md)
843. [AdminAccessGate](modules/AdminAccessGate.md)
844. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
845. [agentService](modules/agentService.md)
846. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
847. [useWaitingAgents](modules/useWaitingAgents.md)
848. [agentService.test](modules/agentService.test.md)
849. [deliveryMetricsService](modules/deliveryMetricsService.md)
850. [discussionService](modules/discussionService.md)
851. [emailSettingsService](modules/emailSettingsService.md)
852. [executionUsageService](modules/executionUsageService.md)
853. [ganttService](modules/ganttService.md)
854. [githubService](modules/githubService.md)
855. [labelService](modules/labelService.md)
856. [LabelSelector](modules/LabelSelector.md)
857. [outboundWebhookService](modules/outboundWebhookService.md)
858. [planShareService](modules/planShareService.md)
859. [planningInputService](modules/planningInputService.md)
860. [usePlanningObservation](modules/usePlanningObservation.md)
861. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
862. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
863. [calendarService](modules/calendarService.md)
864. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
865. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
866. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
867. [PersonCapacity](modules/PersonCapacity.md)
868. [PersonCapacity.test](modules/PersonCapacity.test.md)
869. [exportService](modules/exportService.md)
870. [IterationImportDialog](modules/IterationImportDialog.md)
871. [iterationService](modules/iterationService.md)
872. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
873. [planProgress.test](modules/planProgress.test.md)
874. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
875. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
876. [useWorkScope](modules/useWorkScope.md)
877. [useAnalyticsScope](modules/useAnalyticsScope.md)
878. [useWorkScope.test](modules/useWorkScope.test.md)
879. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
880. [IdentityProvider](modules/IdentityProvider.md)
881. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
882. [useLiveWindow.test](modules/useLiveWindow.test.md)
883. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
884. [planningInputService.test](modules/planningInputService.test.md)
885. [projectService](modules/projectService.md)
886. [AddMilestoneModal](modules/AddMilestoneModal.md)
887. [SetDatesPopover](modules/SetDatesPopover.md)
888. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
889. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
890. [CreateProjectModal](modules/CreateProjectModal.md)
891. [FirstRunLanding](modules/FirstRunLanding.md)
892. [useFirstRunProgress](modules/useFirstRunProgress.md)
893. [useGetStarted](modules/useGetStarted.md)
894. [useNextSetupAction](modules/useNextSetupAction.md)
895. [NextStepEmptyState](modules/NextStepEmptyState.md)
896. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
897. [releaseService](modules/releaseService.md)
898. [requestSourceService](modules/requestSourceService.md)
899. [savedViewService](modules/savedViewService.md)
900. [schedulingRulesService](modules/schedulingRulesService.md)
901. [sessionService](modules/sessionService.md)
902. [snapshotService](modules/snapshotService.md)
903. [snapshotVersions.test](modules/snapshotVersions.test.md)
904. [systemSettingsService](modules/systemSettingsService.md)
905. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
906. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
907. [taskService](modules/taskService.md)
908. [DeliveryDependencies](modules/DeliveryDependencies.md)
909. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
910. [ImportTasksModal](modules/ImportTasksModal.md)
911. [MetricCount](modules/MetricCount.md)
912. [TaskContextSummary](modules/TaskContextSummary.md)
913. [TaskDependencySelector](modules/TaskDependencySelector.md)
914. [TaskMergeDialog](modules/TaskMergeDialog.md)
915. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
916. [TaskPostponeForm](modules/TaskPostponeForm.md)
917. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
918. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
919. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
920. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
921. [useAgentRowFacts](modules/useAgentRowFacts.md)
922. [useTaskReviewer](modules/useTaskReviewer.md)
923. [TaskReviewer](modules/TaskReviewer.md)
924. [TriageActionModal](modules/TriageActionModal.md)
925. [overviewBacklog](modules/overviewBacklog.md)
926. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
927. [teamService](modules/teamService.md)
928. [TeamForm](modules/TeamForm.md)
929. [TeamForm.test](modules/TeamForm.test.md)
930. [capacityMutations](modules/capacityMutations.md)
931. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
932. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
933. [GanttBarInputs](modules/GanttBarInputs.md)
934. [AssigneePicker](modules/AssigneePicker.md)
935. [useTaskRowEdits](modules/useTaskRowEdits.md)
936. [useIterationRowData](modules/useIterationRowData.md)
937. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
938. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
939. [ImportTeamModal](modules/ImportTeamModal.md)
940. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
941. [VacationCsvImport](modules/VacationCsvImport.md)
942. [sampleProject](modules/sampleProject.md)
943. [SampleProjectAction](modules/SampleProjectAction.md)
944. [LocalProfilePicker](modules/LocalProfilePicker.md)
945. [GetStartedPanel](modules/GetStartedPanel.md)
946. [AccountMenu](modules/AccountMenu.md)
947. [UserSessionBadge](modules/UserSessionBadge.md)
948. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
949. [IdentityProvider.test](modules/IdentityProvider.test.md)
950. [assignmentOptions](modules/assignmentOptions.md)
951. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
952. [templateService](modules/templateService.md)
953. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
954. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
955. [timeEntryService](modules/timeEntryService.md)
956. [useTimeEntries](modules/useTimeEntries.md)
957. [timeEntryService.test](modules/timeEntryService.test.md)
958. [triageService](modules/triageService.md)
959. [AppSidebar](modules/AppSidebar.md)
960. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
961. [AppSidebar.test](modules/AppSidebar.test.md)
962. [QuickCapture](modules/QuickCapture.md)
963. [QuickCapture.test](modules/QuickCapture.test.md)
964. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
965. [usePlanningReadiness](modules/usePlanningReadiness.md)
966. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
967. [planningScope.test](modules/planningScope.test.md)
968. [workspaceApi](modules/workspaceApi.md)
969. [pageChrome.test](modules/pageChrome.test.md)
970. [apiError.routing.test](modules/apiError.routing.test.md)
971. [copyText](modules/copyText.md)
972. [focusLifecycle](modules/focusLifecycle.md)
973. [focusLifecycle.test](modules/focusLifecycle.test.md)
974. [formatDate](modules/formatDate.md)
975. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
976. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
977. [VacationManager](modules/VacationManager.md)
978. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
979. [IterationForm](modules/IterationForm.md)
980. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
981. [IterationForm.test](modules/IterationForm.test.md)
982. [ScopeBar](modules/ScopeBar.md)
983. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
984. [ScopeBar.test](modules/ScopeBar.test.md)
985. [NotificationsPanel](modules/NotificationsPanel.md)
986. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
987. [PlanShareSection](modules/PlanShareSection.md)
988. [PlanReviewSection](modules/PlanReviewSection.md)
989. [PlanShareSection.test](modules/PlanShareSection.test.md)
990. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
991. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
992. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
993. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
994. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
995. [TaskDiscussion](modules/TaskDiscussion.md)
996. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
997. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
998. [TaskReviewHistory](modules/TaskReviewHistory.md)
999. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
1000. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
1001. [TimeEntriesReport](modules/TimeEntriesReport.md)
1002. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
1003. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
1004. [ModelCatalog](modules/ModelCatalog.md)
1005. [RuntimeIdentity](modules/RuntimeIdentity.md)
1006. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
1007. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
1008. [ConnectionSteps](modules/ConnectionSteps.md)
1009. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
1010. [TeamProfileManager](modules/TeamProfileManager.md)
1011. [TeamDirectory](modules/TeamDirectory.md)
1012. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
1013. [TriageRow](modules/TriageRow.md)
1014. [TriageList](modules/TriageList.md)
1015. [TriageList.test](modules/TriageList.test.md)
1016. [TriageSuggestions](modules/TriageSuggestions.md)
1017. [planEvidence](modules/planEvidence.md)
1018. [PlanSharePage](modules/PlanSharePage.md)
1019. [PlanSharePage.test](modules/PlanSharePage.test.md)
1020. [scopedPageRender.test](modules/scopedPageRender.test.md)
1021. [graphLimitError](modules/graphLimitError.md)
1022. [modelRouting](modules/modelRouting.md)
1023. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
1024. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
1025. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1026. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1027. [modelRouting.test](modules/modelRouting.test.md)
1028. [protectedQueries](modules/protectedQueries.md)
1029. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1030. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1031. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1032. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1033. [AgentAccessPanel](modules/AgentAccessPanel.md)
1034. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1035. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1036. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1037. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1038. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1039. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1040. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1041. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1042. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1043. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1044. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1045. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1046. [usePipeline](modules/usePipeline.md)
1047. [AgentModelAdministration](modules/AgentModelAdministration.md)
1048. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1049. [TeamPage](modules/TeamPage.md)
1050. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1051. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1052. [TeamPage.test](modules/TeamPage.test.md)
1053. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1054. [routingCheck](modules/routingCheck.md)
1055. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1056. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1057. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1058. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1059. [TaskReassign](modules/TaskReassign.md)
1060. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1061. [TaskSelectionBar](modules/TaskSelectionBar.md)
1062. [safeUrl](modules/safeUrl.md)
1063. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1064. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1065. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1066. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1067. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1068. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1069. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1070. [TriageDetailPanel](modules/TriageDetailPanel.md)
1071. [TriageConvertSource](modules/TriageConvertSource.md)
1072. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1073. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1074. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1075. [ContextHelp](modules/ContextHelp.md)
1076. [AppTopNav](modules/AppTopNav.md)
1077. [AppTopNav.test](modules/AppTopNav.test.md)
1078. [ContextHelp.test](modules/ContextHelp.test.md)
1079. [shellViewport.test](modules/shellViewport.test.md)
1080. [AccountMenu.test](modules/AccountMenu.test.md)
1081. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1082. [SettingsPage](modules/SettingsPage.md)
1083. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1084. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1085. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1086. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1087. [taskFilterDefaults](modules/taskFilterDefaults.md)
1088. [TaskFiltersBar](modules/TaskFiltersBar.md)
1089. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1090. [taskViewParams](modules/taskViewParams.md)
1091. [taskViewParams.test](modules/taskViewParams.test.md)
1092. [taskViewState](modules/taskViewState.md)
1093. [savedViewState](modules/savedViewState.md)
1094. [useSavedViewManager](modules/useSavedViewManager.md)
1095. [savedViewState.test](modules/savedViewState.test.md)
1096. [taskFilters](modules/taskFilters.md)
1097. [taskFilters.test](modules/taskFilters.test.md)
1098. [taskState](modules/taskState.md)
1099. [ReleaseForm](modules/ReleaseForm.md)
1100. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1101. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1102. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1103. [StatusChangeControl](modules/StatusChangeControl.md)
1104. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1105. [TaskWorkPanel](modules/TaskWorkPanel.md)
1106. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1107. [TaskPostponement.test](modules/TaskPostponement.test.md)
1108. [TaskReadView](modules/TaskReadView.md)
1109. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1110. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1111. [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md)
1112. [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md)
1113. [TaskReadView.test](modules/TaskReadView.test.md)
1114. [TaskReassign.test](modules/TaskReassign.test.md)
1115. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1116. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1117. [taskSearchResults](modules/taskSearchResults.md)
1118. [CommandMenu](modules/CommandMenu.md)
1119. [AppShell](modules/AppShell.md)
1120. [App](modules/App.md)
1121. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1122. [AppShell.test](modules/AppShell.test.md)
1123. [CommandMenu.test](modules/CommandMenu.test.md)
1124. [taskStateChip](modules/taskStateChip.md)
1125. [KanbanCard](modules/KanbanCard.md)
1126. [KanbanColumn](modules/KanbanColumn.md)
1127. [KanbanColumn.test](modules/KanbanColumn.test.md)
1128. [TaskRow](modules/TaskRow.md)
1129. [StoppedWork.test](modules/StoppedWork.test.md)
1130. [TaskRow.test](modules/TaskRow.test.md)
1131. [src_main](modules/src_main.md)
1132. [SettingsPage.test](modules/SettingsPage.test.md)
1133. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1134. [teamMemberLabels](modules/teamMemberLabels.md)
1135. [InitiativeForm](modules/InitiativeForm.md)
1136. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1137. [RoadmapView](modules/RoadmapView.md)
1138. [RoadmapView.test](modules/RoadmapView.test.md)
1139. [sampleProject.test](modules/sampleProject.test.md)
1140. [templateDefaults](modules/templateDefaults.md)
1141. [ProjectForm](modules/ProjectForm.md)
1142. [ProjectForm.test](modules/ProjectForm.test.md)
1143. [TaskForm](modules/TaskForm.md)
1144. [AssigneePicker.test](modules/AssigneePicker.test.md)
1145. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1146. [BacklogPanel](modules/BacklogPanel.md)
1147. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1148. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1149. [TaskEditDrawer](modules/TaskEditDrawer.md)
1150. [GanttChart](modules/GanttChart.md)
1151. [GanttChart.test](modules/GanttChart.test.md)
1152. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1153. [ProjectTaskTree](modules/ProjectTaskTree.md)
1154. [ProjectTasksTab](modules/ProjectTasksTab.md)
1155. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1156. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1157. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1158. [TaskForm.test](modules/TaskForm.test.md)
1159. [TaskFormSections.test](modules/TaskFormSections.test.md)
1160. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1161. [GanttPage](modules/GanttPage.md)
1162. [GanttPage.test](modules/GanttPage.test.md)
1163. [MyWorkPage](modules/MyWorkPage.md)
1164. [MyWorkPage.test](modules/MyWorkPage.test.md)
1165. [TriagePage](modules/TriagePage.md)
1166. [TriagePage.test](modules/TriagePage.test.md)
1167. [ganttChrome.test](modules/ganttChrome.test.md)
1168. [visibleWork](modules/visibleWork.md)
1169. [KanbanBoard](modules/KanbanBoard.md)
1170. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1171. [KanbanBoard.test](modules/KanbanBoard.test.md)
1172. [TaskList](modules/TaskList.md)
1173. [TaskList.test](modules/TaskList.test.md)
1174. [overviewSignals](modules/overviewSignals.md)
1175. [PipelineView](modules/PipelineView.md)
1176. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1177. [overviewSignals.test](modules/overviewSignals.test.md)
1178. [TasksPage](modules/TasksPage.md)
1179. [backlogScope.test](modules/backlogScope.test.md)
1180. [TasksPage.board.test](modules/TasksPage.board.test.md)
1181. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1182. [TasksPage.test](modules/TasksPage.test.md)
1183. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1184. [visibleWork.test](modules/visibleWork.test.md)
1185. [workNumbers](modules/workNumbers.md)
1186. [OnTrackSummary](modules/OnTrackSummary.md)
1187. [StatusDistribution](modules/StatusDistribution.md)
1188. [IterationOutlook.test](modules/IterationOutlook.test.md)
1189. [CapacityTable](modules/CapacityTable.md)
1190. [TeamList](modules/TeamList.md)
1191. [CapacitySection](modules/CapacitySection.md)
1192. [CapacitySection.test](modules/CapacitySection.test.md)
1193. [IterationCapacityLine](modules/IterationCapacityLine.md)
1194. [TeamList.test](modules/TeamList.test.md)
1195. [IterationList](modules/IterationList.md)
1196. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1197. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1198. [PlanBlockersSection](modules/PlanBlockersSection.md)
1199. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1200. [PlanScheduleSection](modules/PlanScheduleSection.md)
1201. [PlanWorkSection](modules/PlanWorkSection.md)
1202. [projectDetailShared](modules/projectDetailShared.md)
1203. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1204. [MilestonesSection](modules/MilestonesSection.md)
1205. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1206. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1207. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1208. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1209. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1210. [WorkMetricsLine](modules/WorkMetricsLine.md)
1211. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1212. [MetricCount.test](modules/MetricCount.test.md)
1213. [planningLinks.test](modules/planningLinks.test.md)
1214. [AnalyticsPage](modules/AnalyticsPage.md)
1215. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1216. [scopedPages.test](modules/scopedPages.test.md)
1217. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1218. [OverviewPage](modules/OverviewPage.md)
1219. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1220. [OverviewPage.test](modules/OverviewPage.test.md)
1221. [PlanPage](modules/PlanPage.md)
1222. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1223. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1224. [PlanIterations.test](modules/PlanIterations.test.md)
1225. [PlanPage.test](modules/PlanPage.test.md)
1226. [ProjectDetailPage](modules/ProjectDetailPage.md)
1227. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1228. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1229. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1230. [ProjectsPage](modules/ProjectsPage.md)
1231. [ProjectsPage.test](modules/ProjectsPage.test.md)
1232. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1233. [vite.config](modules/vite.config.md)
1234. [vitest.config](modules/vitest.config.md)
1235. [create_agent_actor](modules/create_agent_actor.md)
1236. [generate_workchord_keys](modules/generate_workchord_keys.md)
1237. [setup_agent_team](modules/setup_agent_team.md)
1238. [build_agent_skills](modules/build_agent_skills.md)
1239. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1240. [android_qualification](modules/android_qualification.md)
1241. [android_web_peer](modules/android_web_peer.md)
1242. [apt_runtime](modules/apt_runtime.md)
1243. [browser_performance](modules/browser_performance.md)
1244. [browser_planning_inputs](modules/browser_planning_inputs.md)
1245. [browser_worker](modules/browser_worker.md)
1246. [browser_managed_work](modules/browser_managed_work.md)
1247. [browser_write_readback](modules/browser_write_readback.md)
1248. [check_markdown_links](modules/check_markdown_links.md)
1249. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1250. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1251. [ci_runtime](modules/ci_runtime.md)
1252. [classify_change_scope](modules/classify_change_scope.md)
1253. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1254. [postgres_runtime](modules/postgres_runtime.md)
1255. [qualify_iteration_job](modules/qualify_iteration_job.md)
1256. [run_android_checks](modules/run_android_checks.md)
1257. [run_disposable_checks](modules/run_disposable_checks.md)
1258. [select_backend_tests](modules/select_backend_tests.md)
1259. [serve_disposable_api](modules/serve_disposable_api.md)
1260. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1261. [test_apt_runtime](modules/test_apt_runtime.md)
1262. [test_check_markdown_links](modules/test_check_markdown_links.md)
1263. [test_ci_runtime](modules/test_ci_runtime.md)
1264. [test_classify_change_scope](modules/test_classify_change_scope.md)
1265. [test_database_shards](modules/test_database_shards.md)
1266. [test_native_runtimes](modules/test_native_runtimes.md)
1267. [test_select_backend_tests](modules/test_select_backend_tests.md)
1268. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1269. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1270. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1271. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1272. [generate_client_contract](modules/generate_client_contract.md)
1273. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1274. [load_common](modules/load_common.md)
1275. [collect](modules/collect.md)
1276. [result](modules/result.md)
1277. [compare](modules/compare.md)
1278. [finalize](modules/finalize.md)
1279. [qualify](modules/qualify.md)
1280. [resilience](modules/resilience.md)
1281. [run](modules/run.md)
1282. [seal](modules/seal.md)
1283. [seed](modules/seed.md)
1284. [source_binding](modules/source_binding.md)
1285. [local_baseline](modules/local_baseline.md)
1286. [service_worksets](modules/service_worksets.md)
1287. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1288. [isolated_rehearsal](modules/isolated_rehearsal.md)
1289. [seed_adoption_env](modules/seed_adoption_env.md)
1290. [write_deployment_record](modules/write_deployment_record.md)

## Module-level side effects

| Module | Import-time calls |
|--------|-------------------|
| [acceptance_artifacts](modules/acceptance_artifacts.md) | `RECEIPT_NAME = re.compile`, `PUBLIC_PIN_NAME = re.compile` |
| [build_identity](modules/build_identity.md) | `BUILD_IDENTITY_PATH = Path` |
| [iteration_release](modules/iteration_release.md) | `SHA = re.compile`, `ENVIRONMENT_NAME = re.compile`, `DEPLOYMENT_ENVIRONMENT = re.compile`, `REMOTE_NAME = re.compile` |
| [iteration_review](modules/iteration_review.md) | `SERVER_APPROVAL_FEATURES = frozenset` |
| [app_database](modules/app_database.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `engine = create_async_engine`, `install_database_instrumentation`, `async_session_maker = async_sessionmaker` |
| [database_config](modules/database_config.md) | `_POSTGRESQL_CONNECTION_QUERY_KEYS = frozenset`, `_APPLICATION_NAME_PATTERN = re.compile`, `_POSTGRESQL_ROLE_PATTERN = re.compile` |
| [catalog](modules/catalog.md) | `TARGET_OWNED_TABLES = frozenset`, `TEXT_JSON_COLUMNS = frozenset` |
| [database_migration_closeout](modules/database_migration_closeout.md) | `POSTGRESQL_VERSION_PATTERN = re.compile`, `SAFE_IDENTIFIER_PATTERN = re.compile`, `APPLICATION_VERSION_PATTERN = re.compile`, `RELEASE_GATE_IDS = tuple`, `NON_WAIVABLE_TASKS = frozenset`, `NON_WAIVABLE_GATES = frozenset` |
| [database_migration_cutover](modules/database_migration_cutover.md) | `SHA256_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `IMAGE_PATTERN = re.compile`, `GATE_IDS = tuple`, `OPERATOR_ROLES = frozenset`, `DOCUMENTATION_CHECKS = frozenset`, `QUALIFICATION_GATES = frozenset` |
| [source](modules/source.md) | `DRAIN_EVIDENCE_MAX_AGE = timedelta` |
| [transfer](modules/transfer.md) | `MIGRATION_LOADER_LOCK_NAMESPACE = int.from_bytes`, `REPAIR_OWNED_TABLES = frozenset` |
| [database_runtime](modules/database_runtime.md) | `logger = logging.getLogger`, `T = TypeVar`, `RETRYABLE_TRANSACTION_SQLSTATES = frozenset`, `RETRYABLE_CONNECTION_SQLSTATES = frozenset` |
| [app_main](modules/app_main.md) | `settings = get_settings`, `app = FastAPI`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.add_middleware`, `app.add_middleware`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `mount_mcp_http` |
| [app_maintenance](modules/app_maintenance.md) | `SAFE_HTTP_METHODS = frozenset`, `_CORRELATION_ID_PATTERN = re.compile` |
| [mcp_agent_tools](modules/mcp_agent_tools.md) | `_AGENT_ASSIGNMENT_CREATE_ADAPTER = TypeAdapter`, `_AGENT_ASSIGNMENT_UPDATE_ADAPTER = TypeAdapter`, `_AGENT_WORK_BEGIN_ADAPTER = TypeAdapter` |
| [mcp_server](modules/mcp_server.md) | `_http_agent_key = ContextVar`, `READ_ONLY_TOOL = ToolAnnotations`, `WRITE_TOOL = ToolAnnotations`, `REMOVAL_TOOL = ToolAnnotations`, `mcp = create_mcp_server` |
| [migrations_env](modules/migrations_env.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `config.set_main_option`, `fileConfig`, `run_migrations_offline`, `run_migrations_online` |
| [models_agent](modules/models_agent.md) | `TeamMemberProfile.agent_connected = column_property` |
| [models_calendar](modules/models_calendar.md) | `iteration_annual_calendars = Table`, `profile_annual_calendars = Table` |
| [delivery_observation](modules/delivery_observation.md) | `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen` |
| [models_execution_usage](modules/models_execution_usage.md) | `event.listen`, `event.listen` |
| [recovery](modules/recovery.md) | `event.listen` |
| [models_release](modules/models_release.md) | `release_tasks = Table` |
| [models_runtime_observation](modules/models_runtime_observation.md) | `event.listen` |
| [models_task_replacement](modules/models_task_replacement.md) | `Task.successor_task_id = column_property`, `Task.successor_kind = column_property` |
| [team_member](modules/team_member.md) | `TeamMember.assignee_kind = column_property` |
| [observability](modules/observability.md) | `logger = logging.getLogger` |
| [refusal_next_steps](modules/refusal_next_steps.md) | `_RECORD_PROVENANCE = _step`, `_ASSIGN_INDEPENDENT_VERIFIER = _step`, `_READY_TEAM_ACTOR = _step`, `NOT_REFUSAL_CODES = frozenset` |
| [routers_agent](modules/routers_agent.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [agent_catalog](modules/agent_catalog.md) | `router = APIRouter` |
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
| [routers_identity](modules/routers_identity.md) | `router = APIRouter` |
| [routers_intake](modules/routers_intake.md) | `router = APIRouter` |
| [iterations](modules/iterations.md) | `router = APIRouter` |
| [labels](modules/labels.md) | `router = APIRouter` |
| [routers_llm](modules/routers_llm.md) | `router = APIRouter` |
| [maintenance_windows](modules/maintenance_windows.md) | `router = APIRouter` |
| [outbound_webhooks](modules/outbound_webhooks.md) | `router = APIRouter` |
| [plan_shares](modules/plan_shares.md) | `router = APIRouter` |
| [projects](modules/projects.md) | `router = APIRouter` |
| [request_sources](modules/request_sources.md) | `router = APIRouter` |
| [saved_views](modules/saved_views.md) | `router = APIRouter` |
| [routers_scheduling_rules](modules/routers_scheduling_rules.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_session](modules/routers_session.md) | `router = APIRouter` |
| [snapshots](modules/snapshots.md) | `router = APIRouter` |
| [routers_system_settings](modules/routers_system_settings.md) | `router = APIRouter` |
| [routers_task_domain](modules/routers_task_domain.md) | `router = APIRouter` |
| [tasks](modules/tasks.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_team](modules/routers_team.md) | `router = APIRouter` |
| [templates](modules/templates.md) | `router = APIRouter` |
| [time_entries](modules/time_entries.md) | `router = APIRouter` |
| [routers_triage](modules/routers_triage.md) | `router = APIRouter` |
| [runtime_telemetry](modules/runtime_telemetry.md) | `metrics = MetricRegistry`, `activity = RuntimeActivity`, `correlation_id_context = ContextVar` |
| [schemas_agent](modules/schemas_agent.md) | `SUPPORTED_AGENT_SCOPES = frozenset`, `HARNESS_KIND_PATTERN = re.compile` |
| [agent_routing](modules/agent_routing.md) | `MAX_REASON_CODES = len` |
| [agent_team_setup](modules/agent_team_setup.md) | `_BINDING_KEY_RE = re.compile`, `AGENT_TEAM_ROLE_RULE_FIELDS = frozenset`, `SECRET_QUERY_KEYS = frozenset` |
| [schemas_gantt](modules/schemas_gantt.md) | `GanttTask.model_rebuild` |
| [schemas_task](modules/schemas_task.md) | `TaskResponse.model_rebuild` |
| [agent_readiness](modules/agent_readiness.md) | `DEFAULT_AGENT_CAPABILITY_SLUGS = frozenset`, `DESCRIPTION_SIGNAL_PATTERN = re.compile`, `BULLET_PATTERN = re.compile` |
| [agent_routing_observability](modules/agent_routing_observability.md) | `MAX_ROUTING_OPERATIONAL_EXCLUSIONS = min`, `_COMMON_FIELDS = frozenset`, `_INTEGER_FIELDS = frozenset`, `_BOOLEAN_FIELDS = frozenset`, `_DIGEST_FIELDS = frozenset`, `_CODE_LIST_FIELDS = frozenset`, `_EXCLUSION_FIELDS = frozenset` |
| [agent_routing_policy](modules/agent_routing_policy.md) | `MODEL_FAILURE_CATEGORIES = frozenset`, `SERVER_OWNED_ROUTING_SNAPSHOT_SCHEMAS = frozenset`, `CONTEXT_TIER_ORDER = MappingProxyType`, `EFFORT_ORDER = MappingProxyType`, `COST_TIER_ORDER = MappingProxyType`, `LATENCY_TIER_ORDER = MappingProxyType`, `DIFFICULTY_BAND_ORDER = MappingProxyType`, `REVIEW_MODE_ORDER = MappingProxyType`, `ROUTING_SKILL_KEYS = frozenset`, `CAPABILITY_LABEL_SKILL_KEYS = MappingProxyType`, `REASON_CODE_RULES = MappingProxyType`, `ASSESSMENT_REASON_CODES = frozenset`, `VALID_ASSIGNMENT_INTENTS = MappingProxyType` |
| [agent_routing_rollout](modules/agent_routing_rollout.md) | `_BLOCKER_CODE_PATTERN = re.compile`, `_TOPOLOGY_ID_PATTERN = re.compile`, `_topology_readiness_context = ContextVar` |
| [agent_service](modules/agent_service.md) | `ALL_AGENT_SCOPES = sorted` |
| [agent_skill_bundle_service](modules/agent_skill_bundle_service.md) | `logger = logging.getLogger` |
| [agent_team_setup_service](modules/agent_team_setup_service.md) | `CALLER_PRESENCE_BLOCKERS = frozenset` |
| [agent_work_service](modules/agent_work_service.md) | `logger = logging.getLogger` |
| [assignee_recommendation_service](modules/assignee_recommendation_service.md) | `TOKEN_PATTERN = re.compile` |
| [email_settings_service](modules/email_settings_service.md) | `logger = logging.getLogger` |
| [execution_planning_window](modules/execution_planning_window.md) | `PLANNING_ONLY_FIELDS = frozenset` |
| [github_status_service](modules/github_status_service.md) | `logger = logging.getLogger` |
| [import_review_service](modules/import_review_service.md) | `_DIGEST_PATTERN = re.compile` |
| [language_service](modules/language_service.md) | `_CYRILLIC_RE = re.compile`, `_LATIN_RE = re.compile`, `logger = logging.getLogger` |
| [llm_service](modules/llm_service.md) | `logger = logging.getLogger` |
| [maintenance_window_service](modules/maintenance_window_service.md) | `MAX_WINDOW = timedelta` |
| [notification_service](modules/notification_service.md) | `logger = logging.getLogger` |
| [outbound_webhook_service](modules/outbound_webhook_service.md) | `logger = logging.getLogger` |
| [planning_window_reconciliation](modules/planning_window_reconciliation.md) | `_EVIDENCE_DIGEST = re.compile`, `_SNAPSHOT_CACHE = OrderedDict`, `_CACHE_LOCK = Lock` |
| [routing_calibration_contract_service](modules/routing_calibration_contract_service.md) | `_REVIEW_CLOCK_SKEW = timedelta` |
| [scheduler_service](modules/scheduler_service.md) | `logger = logging.getLogger` |
| [scheduling_rules_service](modules/scheduling_rules_service.md) | `logger = logging.getLogger`, `CONDITION_PATTERN = re.compile` |
| [session_service](modules/session_service.md) | `_SESSION_TOKEN_PATTERN = re.compile` |
| [snapshot_service](modules/snapshot_service.md) | `SNAPSHOTS_DIR = Path`, `SNAPSHOT_REASON_PATTERN = re.compile`, `SNAPSHOT_FILENAME_PATTERN = re.compile` |
| [system_settings_service](modules/system_settings_service.md) | `logger = logging.getLogger`, `LEGACY_EMAIL_SETTINGS_FILE = Path` |
| [task_display_state](modules/task_display_state.md) | `STORED_STATES = tuple` |
| [task_reactivation_service](modules/task_reactivation_service.md) | `logger = logging.getLogger` |
| [task_replacement_service](modules/task_replacement_service.md) | `logger = logging.getLogger` |
| [task_routing_service](modules/task_routing_service.md) | `_TEXT_ROUTING = re.compile`, `_FIRST_SENTENCE = re.compile`, `_INLINE = re.compile`, `_MOVES = re.compile`, `_REVIEWER = re.compile`, `_INDEPENDENT = re.compile` |
| [web_intake_service](modules/web_intake_service.md) | `default_web_intake_rate_limiter = WebIntakeRateLimiter` |
| [settings_read](modules/settings_read.md) | `READABLE_SETTINGS_PATHS = frozenset` |
| [github_links](modules/github_links.md) | `_FULL_COMMIT_SHA = re.compile` |
| [text_similarity](modules/text_similarity.md) | `TOKEN_PATTERN = re.compile` |
| [test_autonomy_foundation](modules/test_autonomy_foundation.md) | `NOW = datetime` |
| [test_server_acceptance](modules/test_server_acceptance.md) | `NOW = datetime.now(UTC).replace`, `PRIVATE_KEY = Ed25519PrivateKey.from_private_bytes`, `PUBLIC_KEY_BYTES = PRIVATE_KEY.public_key().public_bytes`, `PUBLIC_KEY_BASE64 = base64.b64encode(PUBLIC_KEY_BYTES).decode` |
| [test_work_package_service](modules/test_work_package_service.md) | `DIGESTS = tuple` |
| [conftest](modules/conftest.md) | `os.environ.setdefault` |
| [postgresql_migrations_env](modules/postgresql_migrations_env.md) | `run_migrations_offline`, `run_migrations_online` |
| [test_catalog_effort_migration](modules/test_catalog_effort_migration.md) | `_CATALOG_ROW = text` |
| [test_populated_history_migration](modules/test_populated_history_migration.md) | `PROJECTS_CREATED = datetime` |
| [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md) | `_CONTRACT_ROW = text` |
| [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md) | `_CATALOG_ROW = text`, `_KEY_ROW = text` |
| [test_task_postponement_migration](modules/test_task_postponement_migration.md) | `AT = datetime` |
| [test_task_supersession_migration](modules/test_task_supersession_migration.md) | `MIGRATION = importlib.import_module` |
| [test_android_cleanup](modules/test_android_cleanup.md) | `sys.path.insert` |
| [test_load_seed_postgresql](modules/test_load_seed_postgresql.md) | `sys.path.insert` |
| [test_load_tooling](modules/test_load_tooling.md) | `sys.path.insert` |
| [test_routing_evidence](modules/test_routing_evidence.md) | `sys.path.insert` |
| [support_database](modules/support_database.md) | `TEST_DATABASE_PATTERN = re.compile`, `TEST_RUNTIME_ROLE_PATTERN = re.compile`, `DEFAULT_POSTGRES_HOSTS = frozenset`, `ADMIN_DATABASES = frozenset` |
| [legacy_iteration](modules/legacy_iteration.md) | `legacy_iterations = Table` |
| [test_agent_discovery_report](modules/test_agent_discovery_report.md) | `NOW = datetime.fromisoformat` |
| [test_agent_key_delivery](modules/test_agent_key_delivery.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module`, `posix_only = pytest.mark.skipif` |
| [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module` |
| [test_agent_routing_service](modules/test_agent_routing_service.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md) | `pytestmark = pytest.mark.usefixtures`, `_FIXED_NOW = datetime` |
| [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_setup](modules/test_agent_team_setup.md) | `pytestmark = pytest.mark.usefixtures`, `both_databases = pytest.mark.parametrize` |
| [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md) | `SPEC = importlib.util.spec_from_file_location`, `setup_agent_team = importlib.util.module_from_spec`, `SPEC.loader.exec_module` |
| [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md) | `FIXED_NOW = datetime` |
| [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md) | `FIXTURE = json.loads` |
| [test_dependency_date_cascade](modules/test_dependency_date_cascade.md) | `PLANNED_START = date`, `LATER_START = date` |
| [test_execution_reconciliation](modules/test_execution_reconciliation.md) | `database_engines = pytest.mark.parametrize` |
| [test_iteration_hooks](modules/test_iteration_hooks.md) | `CLI = Path(sys.executable).with_name` |
| [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md) | `needs_docker = pytest.mark.skipif` |
| [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md) | `READ_NAME = re.compile` |
| [test_native_connections](modules/test_native_connections.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode` |
| [test_observer_sessions](modules/test_observer_sessions.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode`, `OBSERVER_CAP = timedelta`, `PERSON_CAP = timedelta` |
| [test_plan_checkpoints](modules/test_plan_checkpoints.md) | `READY = dict` |
| [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_refusal_next_steps](modules/test_refusal_next_steps.md) | `CODE_SHAPE = re.compile` |
| [test_release_disconnected_work](modules/test_release_disconnected_work.md) | `pytestmark = pytest.mark.usefixtures`, `STALE = timedelta` |
| [test_review_provenance](modules/test_review_provenance.md) | `database_engines = pytest.mark.parametrize` |
| [test_review_provenance_transports](modules/test_review_provenance_transports.md) | `databases = pytest.mark.parametrize` |
| [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md) | `TODAY = date`, `NOW = datetime.fromisoformat` |
| [test_team_pm_recovery](modules/test_team_pm_recovery.md) | `DATABASES = pytest.mark.parametrize` |
| [test_team_topology_read](modules/test_team_topology_read.md) | `pytestmark = pytest.mark.usefixtures` |
| [single-page-toolbar](modules/single-page-toolbar.md) | `CALL = Symbol`, `DYNAMIC = Symbol`, `ALL = Symbol`, `WRAPPERS = Set`, `ELEMENT_FACTORIES = Set`, `MUTATING_METHODS = Set`, `PER_ITEM_METHODS = Set`, `exportCache = Map` |
| [check-bundle-budget](modules/check-bundle-budget.md) | `BUDGETS = freeze` |
| [check-query-feedback](modules/check-query-feedback.md) | `HOOK_KINDS = Map` |
| [check-tailwind-classes](modules/check-tailwind-classes.md) | `semanticRoots = Set`, `colorUtilityPrefixes = sort`, `colorUtilitySource = join`, `semanticRootSource = join`, `semanticClassPattern = RegExp`, `legacyClassPattern = RegExp`, `rawPaletteClassPattern = RegExp`, `darkVariantClassPattern = RegExp`, `arbitraryColorClassPattern = RegExp`, `translucentSemanticTextPattern = RegExp`, `globalsCss = readFileSync`, `semanticColorNames = Set` |
| [check-task-selection-layout](modules/check-task-selection-layout.md) | `appUrl = arg`, `pagePath = arg`, `devtoolsUrl = arg`, `shotsDir = arg`, `maxFirstRow = Number`, `log` |
| [find-unread-i18n-keys](modules/find-unread-i18n-keys.md) | `srcRoot = resolve`, `resourceFiles = Set`, `sourceFiles = filesUnder`, `parsed = Map`, `importMaps = Map`, `english = get`, `englishObject = resolveObject`, `translationProperty = find`, `fullKeys = Set`, `keyLocations = Map`, `subtreeKeys = Map`, `flattenResolved`, `usedLiterals = Set`, `dynamicPrefixes = Set`, `dynamicLookups = Map`, `usedSubtrees = Set`, `relevantDynamicPrefixes = sort`, `unmatched = filter`, `sort`, `retiredUnread = filter`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log` |
| [find-unused-exports](modules/find-unused-exports.md) | `srcRoot = resolve`, `scopes = flatMap`, `sourceFiles = filesUnder`, `parsed = Map`, `exports = Map`, `imported = Map`, `selected = sort`, `log`, `log`, `log` |
| [App.legacyRoutes.test](modules/App.legacyRoutes.test.md) | `mock`, `mock`, `describe` |
| [App](modules/App.md) | `OverviewPage = lazy`, `LandingPage = lazy`, `PlanPage = lazy`, `PlanSharePage = lazy`, `TeamPage = lazy`, `TasksPage = lazy`, `MyWorkPage = lazy`, `NativeConnectionPage = lazy`, `TriagePage = lazy`, `ProjectsPage = lazy`, `ProjectDetailPage = lazy`, `ProjectReleaseDetailPage = lazy`, `GanttPage = lazy`, `AnalyticsPage = lazy`, `SettingsPage = lazy`, `NotFoundPage = lazy` |
| [UserSessionBadge.test](modules/UserSessionBadge.test.md) | `sessionServiceMock = hoisted`, `mock`, `describe` |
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
| [CapacitySection.test](modules/CapacitySection.test.md) | `mock`, `mock`, `mock`, `it`, `capacityApi = hoisted`, `mock`, `mock`, `mock`, `it`, `it`, `it` |
| [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md) | `team = hoisted`, `planning = hoisted`, `mock`, `mock`, `beforeEach`, `describe` |
| [TeamForm.test](modules/TeamForm.test.md) | `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [TeamList.test](modules/TeamList.test.md) | `team = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [Button.test](modules/Button.test.md) | `describe` |
| [Button](modules/Button.md) | `Button = forwardRef` |
| [ButtonLink.test](modules/ButtonLink.test.md) | `describe`, `describe` |
| [ButtonLink](modules/ButtonLink.md) | `ButtonLink = forwardRef` |
| [Checkbox](modules/Checkbox.md) | `Checkbox = forwardRef` |
| [Input.test](modules/Input.test.md) | `describe` |
| [Input](modules/Input.md) | `Input = forwardRef` |
| [Select.test](modules/Select.test.md) | `describe` |
| [Select](modules/Select.md) | `Select = forwardRef` |
| [Textarea](modules/Textarea.md) | `Textarea = forwardRef` |
| [dialogLayer](modules/dialogLayer.md) | `focusableSelector = join` |
| [formControlLabels.test](modules/formControlLabels.test.md) | `root = resolve`, `LABEL_WRAPPERS = Set`, `it` |
| [iconButtonTooltips.test](modules/iconButtonTooltips.test.md) | `root = resolve`, `it` |
| [ToastProvider.test](modules/ToastProvider.test.md) | `describe` |
| [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md) | `afterEach`, `it`, `it` |
| [toast](modules/toast.md) | `ToastContext = createContext` |
| [GanttChart.test](modules/GanttChart.test.md) | `ganttServiceMock = hoisted`, `mock`, `mock`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md) | `t = bind` |
| [TaskEditDrawer.test](modules/TaskEditDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it` |
| [UnscheduledTasks.test](modules/UnscheduledTasks.test.md) | `it`, `it`, `it`, `it` |
| [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `planningMock = hoisted`, `exportMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [IterationForm.test](modules/IterationForm.test.md) | `planningMock = hoisted`, `mock`, `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `calendarServiceMock = hoisted`, `iterationStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [AppShell.test](modules/AppShell.test.md) | `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [AppSidebar.test](modules/AppSidebar.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [AppTopNav.test](modules/AppTopNav.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [BareLayout.test](modules/BareLayout.test.md) | `describe` |
| [CommandMenu.test](modules/CommandMenu.test.md) | `lookup = hoisted`, `mock`, `projects = hoisted`, `mock`, `savedViews = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [ContextHelp.test](modules/ContextHelp.test.md) | `describe` |
| [ScopeBar.test](modules/ScopeBar.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [planProgressPlacement.test](modules/planProgressPlacement.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [shellViewport.test](modules/shellViewport.test.md) | `planningSummaryMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe` |
| [PlanReturnBar.test](modules/PlanReturnBar.test.md) | `describe` |
| [PlanShareSection.test](modules/PlanShareSection.test.md) | `service = hoisted`, `mock`, `describe` |
| [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md) | `reader = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md) | `describe` |
| [ProjectForm.test](modules/ProjectForm.test.md) | `projects = hoisted`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `describe` |
| [ProjectForm](modules/ProjectForm.md) | `projectStatusValues = map`, `projectHealthValues = map` |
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
| [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md) | `labelServiceMock = hoisted`, `templateServiceMock = hoisted`, `toastMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md) | `mock`, `it` |
| [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md) | `describe` |
| [settingsFieldLabels.test](modules/settingsFieldLabels.test.md) | `describe` |
| [sharedUnlock](modules/sharedUnlock.md) | `SharedUnlockContext = createContext`, `SettingsReadOnlyContext = createContext` |
| [AssigneePicker.test](modules/AssigneePicker.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it` |
| [DeliveryDependencies.test](modules/DeliveryDependencies.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md) | `service = hoisted`, `tasks = hoisted`, `mock`, `mock`, `onTaskUpdated = fn`, `beforeEach`, `describe` |
| [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md) | `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [KanbanBoard.test](modules/KanbanBoard.test.md) | `dragState = hoisted`, `taskServiceMock = hoisted`, `teamServiceMock = hoisted`, `planningMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [KanbanColumn.test](modules/KanbanColumn.test.md) | `mock`, `mock`, `describe`, `describe` |
| [MetricCount.test](modules/MetricCount.test.md) | `service = hoisted`, `mock`, `describe` |
| [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md) | `lookup = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it` |
| [PersonCapacity.test](modules/PersonCapacity.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [PipelineTaskEvidence](modules/PipelineTaskEvidence.md) | `RUN_STATUSES = Set`, `MODEL_TRUST_STATES = Set` |
| [PipelineView](modules/PipelineView.md) | `HUMAN_GATED_STAGES = Set` |
| [QuickCapture.test](modules/QuickCapture.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it` |
| [SavedViewsControl](modules/SavedViewsControl.md) | `t = bind` |
| [StoppedWork.test](modules/StoppedWork.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md) | `describe` |
| [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md) | `t = bind` |
| [TaskBriefEditor.test](modules/TaskBriefEditor.test.md) | `describe` |
| [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskBulkReassign.test](modules/TaskBulkReassign.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskDependencySelector](modules/TaskDependencySelector.md) | `t = bind` |
| [TaskDiscussion.test](modules/TaskDiscussion.test.md) | `service = hoisted`, `mock`, `describe` |
| [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `it` |
| [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md) | `history = hoisted`, `briefs = hoisted`, `reviews = hoisted`, `mock`, `describe`, `it`, `it` |
| [TaskFiltersBar.test](modules/TaskFiltersBar.test.md) | `mock`, `mock`, `mock`, `describe` |
| [TaskForm.test](modules/TaskForm.test.md) | `api = hoisted`, `mock`, `describe`, `describe` |
| [TaskFormSections.test](modules/TaskFormSections.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskList.test](modules/TaskList.test.md) | `taskServiceMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `teamMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `describe`, `describe`, `describe` |
| [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md) | `service = hoisted`, `mock`, `mock`, `describe` |
| [TaskPostponement.test](modules/TaskPostponement.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReadView.brief.test](modules/TaskReadView.brief.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `it.each(['en', 'ru'])` |
| [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `task = fixture`, `other = fixture`, `beforeEach`, `describe` |
| [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskReadView.test](modules/TaskReadView.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReassign.test](modules/TaskReassign.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe` |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | `service = hoisted`, `mock`, `mock`, `describe`, `describe` |
| [TaskReviewHistory.test](modules/TaskReviewHistory.test.md) | `mock`, `it` |
| [TaskRow.test](modules/TaskRow.test.md) | `describe` |
| [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md) | `service = hoisted`, `iterations = hoisted`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | `taskServiceMock = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel](modules/TaskTimelinePanel.md) | `t = bind`, `LOOPBACK_HOSTS = Set` |
| [TaskWorkPanel.test](modules/TaskWorkPanel.test.md) | `service = hoisted`, `mock`, `mock`, `describe`, `it`, `describe`, `describe`, `describe`, `it` |
| [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md) | `service = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it.each([true, false])`, `it` |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [taskDraftStorage.test](modules/taskDraftStorage.test.md) | `it` |
| [useDraftDismissal.test](modules/useDraftDismissal.test.md) | `it`, `describe`, `it` |
| [useSavedViewManager](modules/useSavedViewManager.md) | `t = bind` |
| [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `mock`, `mock`, `describe`, `describe` |
| [AgentModelAdministration.test](modules/AgentModelAdministration.test.md) | `agentAccessMock = hoisted`, `adminAccessMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md) | `mock`, `mock`, `mock`, `service = mocked`, `teams = mocked`, `beforeEach`, `afterEach`, `describe` |
| [ConnectionSteps.test](modules/ConnectionSteps.test.md) | `describe` |
| [ImportTeamModal.test](modules/ImportTeamModal.test.md) | `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | `teamServiceMock = hoisted`, `planningMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe`, `describe`, `describe`, `describe` |
| [directoryModel.test](modules/directoryModel.test.md) | `NOW = parse`, `describe` |
| [TriageList.test](modules/TriageList.test.md) | `describe` |
| [triageUtils](modules/triageUtils.md) | `t = bind` |
| [FilterBar.test](modules/FilterBar.test.md) | `describe` |
| [MasterProgress.test](modules/MasterProgress.test.md) | `describe` |
| [OverflowMenu.test](modules/OverflowMenu.test.md) | `describe` |
| [PageLayout.test](modules/PageLayout.test.md) | `describe` |
| [PageToolbar.layout.test](modules/PageToolbar.layout.test.md) | `css = readFileSync`, `describe` |
| [PageToolbar.test](modules/PageToolbar.test.md) | `describe` |
| [ViewSwitch.test](modules/ViewSwitch.test.md) | `describe` |
| [tone.test](modules/tone.test.md) | `describe` |
| [agentDispatch.test](modules/agentDispatch.test.md) | `describe` |
| [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md) | `SECRET_FIELDS = Set` |
| [manifestLocations.test](modules/manifestLocations.test.md) | `describe` |
| [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md) | `describe` |
| [agentTeamSetup_masters](modules/agentTeamSetup_masters.md) | `AGENT_TEAM_STEP_DEFINITIONS = map` |
| [statusScopes.test](modules/statusScopes.test.md) | `describe` |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | `server = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe` |
| [GetStartedPanel.test](modules/GetStartedPanel.test.md) | `server = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe` |
| [NextStepEmptyState.test](modules/NextStepEmptyState.test.md) | `progress = hoisted`, `mock`, `afterEach`, `describe` |
| [getStartedVisibility](modules/getStartedVisibility.md) | `useGetStartedVisibility = create` |
| [sampleProject.test](modules/sampleProject.test.md) | `mock`, `mock`, `queryClients = Set`, `beforeEach`, `afterEach`, `describe` |
| [sampleProjectStore](modules/sampleProjectStore.md) | `useSampleProject = create` |
| [setupReturn](modules/setupReturn.md) | `useSetupReturn = create` |
| [AccountMenu.test](modules/AccountMenu.test.md) | `service = hoisted`, `mock`, `team = hoisted`, `mock`, `topBarMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md) | `describe` |
| [IdentityProvider.test](modules/IdentityProvider.test.md) | `service = hoisted`, `mock`, `describe` |
| [accountMenuRow](modules/accountMenuRow.md) | `AccountMenuRowContext = createContext` |
| [identityContext](modules/identityContext.md) | `IdentityContext = createContext` |
| [mutationFeedback.test](modules/mutationFeedback.test.md) | `describe` |
| [overviewSignals.test](modules/overviewSignals.test.md) | `describe`, `describe`, `describe`, `describe` |
| [overviewSignals](modules/overviewSignals.md) | `DONE_STATUSES = Set` |
| [planningMasters_masters.test](modules/planningMasters_masters.test.md) | `describe` |
| [planCheckpoints.test](modules/planCheckpoints.test.md) | `describe` |
| [planProgress.test](modules/planProgress.test.md) | `describe` |
| [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md) | `describe` |
| [planningNavigationInvalidation](modules/planningNavigationInvalidation.md) | `READINESS_INPUT_QUERY_ROOTS = Set` |
| [planningTaskIssues.test](modules/planningTaskIssues.test.md) | `describe`, `describe`, `describe` |
| [usePlanningReadiness.test](modules/usePlanningReadiness.test.md) | `serviceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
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
| [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md) | `describe` |
| [emptyStates.test](modules/emptyStates.test.md) | `describe` |
| [englishNames.test](modules/englishNames.test.md) | `describe` |
| [formatsAndWording.test](modules/formatsAndWording.test.md) | `english = flatten`, `describe` |
| [i18n.test](modules/i18n.test.md) | `describe` |
| [planWork.test](modules/planWork.test.md) | `describe` |
| [russianNames.test](modules/russianNames.test.md) | `ALLOWED_STRINGS = Set`, `describe` |
| [seedDisplay.test](modules/seedDisplay.test.md) | `describe` |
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
| [GanttPage.test](modules/GanttPage.test.md) | `ganttServiceMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [LandingPage.test](modules/LandingPage.test.md) | `it`, `it` |
| [MyWorkPage.test](modules/MyWorkPage.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it`, `it`, `it`, `it.each(['active', 'review', 'inbox'])`, `describe`, `describe`, `it.each(['active', 'queued', 'blocked', 'awaiting_review', 'review'])`, `it`, `it.each(['active', 'inbox'])`, `it`, `it`, `it` |
| [NativeConnectionPage.test](modules/NativeConnectionPage.test.md) | `service = hoisted`, `mock`, `request = repeat`, `describe` |
| [OverviewPage.test](modules/OverviewPage.test.md) | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `useAgentAccessMock = hoisted`, `mock`, `useKeylessReaderMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [PlanIterations.test](modules/PlanIterations.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PlanPage.test](modules/PlanPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `scheduleReady = summary`, `describe`, `describe` |
| [PlanSharePage.test](modules/PlanSharePage.test.md) | `planShareServiceMock = hoisted`, `mock`, `describe` |
| [ProjectDetailPage.test](modules/ProjectDetailPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `it`, `it` |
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
])`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each(['project', 'release'] as const)` |
| [ProjectsPage.test](modules/ProjectsPage.test.md) | `projectServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `planningInputServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md) | `api = hoisted`, `mock`, `it`, `it` |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | `adminAccessMock = hoisted`, `mock`, `emailMock = hoisted`, `mock`, `healthMock = hoisted`, `mock`, `calendarServiceMock = hoisted`, `planningMock = hoisted`, `mock`, `mock`, `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `verifyKey = hoisted`, `mock`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.test](modules/SettingsPage.test.md) | `themeStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [SettingsPage](modules/SettingsPage.md) | `SETTINGS_SECTIONS = flatMap` |
| [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md) | `verifyKey = hoisted`, `mock`, `{ field, selfLockingField } = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.board.test](modules/TasksPage.board.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md) | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.test](modules/TasksPage.test.md) | `iterationServiceMock = hoisted`, `workScopeMock = hoisted`, `savedViewServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe`, `passStyles = Map`, `describe` |
| [TeamPage.test](modules/TeamPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [TeamPage.transport.test](modules/TeamPage.transport.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [TriagePage.test](modules/TriagePage.test.md) | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [destinationEmptyStates.test](modules/destinationEmptyStates.test.md) | `beforeEach`, `afterEach`, `describe` |
| [agentService.test](modules/agentService.test.md) | `mock`, `mockedApi = mocked`, `describe` |
| [api](modules/api.md) | `api = create`, `use`, `use` |
| [planningInputService.test](modules/planningInputService.test.md) | `mock`, `beforeEach`, `it`, `it`, `it.each([
    { complete: false }, { resource_id: 8 }, { expected_revisions: { 1: 0 } },
    { expected_revisions: { 1: true } }, { expected_revisions: { '-1': 4 } }, { resource: { id: 8 } },
])` |
| [snapshotVersions.test](modules/snapshotVersions.test.md) | `mock`, `it` |
| [taskDependencyVersions.test](modules/taskDependencyVersions.test.md) | `mock`, `it` |
| [timeEntryService.test](modules/timeEntryService.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [iterationStore.test](modules/iterationStore.test.md) | `describe`, `describe`, `describe` |
| [iterationStore](modules/iterationStore.md) | `useIterationStore = assign` |
| [themeStore](modules/themeStore.md) | `useThemeStore = create<ThemeState>()` |
| [colorRoles.test](modules/colorRoles.test.md) | `css = readFileSync`, `describe` |
| [planning-masters.test](modules/planning-masters.test.md) | `planningMastersCss = readFileSync`, `agentTeamMasterSource = readFileSync`, `describe` |
| [accessibilityInvariants.test](modules/accessibilityInvariants.test.md) | `afterEach`, `describe`, `BARE_ROUTES = Set`, `describe` |
| [ganttChrome.test](modules/ganttChrome.test.md) | `services = hoisted`, `mock`, `mock`, `it` |
| [lintRules.test](modules/lintRules.test.md) | `eslint = ESLint`, `describe` |
| [pageChrome.test](modules/pageChrome.test.md) | `afterEach`, `describe` |
| [renderWithProviders.test](modules/renderWithProviders.test.md) | `describe` |
| [scopedPageRender.test](modules/scopedPageRender.test.md) | `describe` |
| [setup](modules/setup.md) | `afterEach` |
| [apiError.routing.test](modules/apiError.routing.test.md) | `describe` |
| [focusLifecycle.test](modules/focusLifecycle.test.md) | `describe` |
| [modelRouting.test](modules/modelRouting.test.md) | `describe` |
| [modelRouting](modules/modelRouting.md) | `ADVANCED_REASON_CODES = Set`, `INDEPENDENT_REASON_CODES = Set`, `STANDARD_REVIEW_REASON_CODES = Set` |
| [savedViewState.test](modules/savedViewState.test.md) | `describe` |
| [taskFilters.test](modules/taskFilters.test.md) | `describe`, `describe`, `describe`, `describe`, `describe` |
| [teamMemberLabels](modules/teamMemberLabels.md) | `t = bind` |
| [visibleWork.test](modules/visibleWork.test.md) | `it`, `it`, `it` |
| [build_agent_skills](modules/build_agent_skills.md) | `SEMVER_RE = re.compile`, `SKILL_NAME_RE = re.compile`, `COMPATIBILITY_RE = re.compile`, `MARKDOWN_LINK_RE = re.compile`, `URL_RE = re.compile` |
| [build_frontend_image_identity](modules/build_frontend_image_identity.md) | `[artifactRootArg, sourceRevision, outputArg] = slice`, `artifactRoot = resolve`, `output = resolve`, `digest = createHash` |
| [android_web_peer](modules/android_web_peer.md) | `[origin, task, nonce] = slice`, `on`, `on` |
| [apt_runtime](modules/apt_runtime.md) | `UNUSED_RUNNER_HOSTS = frozenset` |
| [browser_managed_work](modules/browser_managed_work.md) | `on`, `on` |
| [browser_performance](modules/browser_performance.md) | `on` |
| [browser_write_readback](modules/browser_write_readback.md) | `on` |
| [check_markdown_links](modules/check_markdown_links.md) | `LINK_PATTERN = re.compile` |
| [check_postgresql_documentation](modules/check_postgresql_documentation.md) | `sys.path.insert`, `DOCUMENTS = tuple`, `LINK_PATTERN = re.compile`, `SHELL_FENCE_PATTERN = re.compile`, `LIVE_SQLITE_COPY_PATTERN = re.compile` |
| [classify_change_scope](modules/classify_change_scope.md) | `sys.path.insert`, `CLASSIFIED_EVENTS = frozenset` |
| [select_backend_tests](modules/select_backend_tests.md) | `WIKI_DIR = PurePosixPath`, `TEST_ROOT = PurePosixPath`, `SHARED_FILES = frozenset`, `SHARED_NAMES = frozenset`, `ROOT_PACKAGES = frozenset`, `GENERIC_NAMES = frozenset`, `_TOKEN = re.compile` |
| [serve_disposable_oidc](modules/serve_disposable_oidc.md) | `url = assert_safe_test_database_url`, `issuer = os.environ.get`, `key = rsa.generate_private_key`, `jwk = json.loads`, `jwk['kid'] = 'disposable-key'`, `app = FastAPI` |
| [test_apt_runtime](modules/test_apt_runtime.md) | `sys.path.insert` |
| [test_check_markdown_links](modules/test_check_markdown_links.md) | `sys.path.insert` |
| [test_ci_runtime](modules/test_ci_runtime.md) | `sys.path.insert` |
| [test_classify_change_scope](modules/test_classify_change_scope.md) | `sys.path.insert` |
| [test_native_runtimes](modules/test_native_runtimes.md) | `sys.path.insert` |
| [test_select_backend_tests](modules/test_select_backend_tests.md) | `sys.path.insert` |
| [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md) | `sys.path.insert` |
| [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md) | `WIKI_DIRECTORY = Path` |
| [collect](modules/collect.md) | `sys.path.insert` |
| [compare](modules/compare.md) | `sys.path.insert` |
| [finalize](modules/finalize.md) | `sys.path.insert` |
| [qualify](modules/qualify.md) | `sys.path.insert`, `IMAGE_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `RUN_GATES = frozenset`, `REPORT_GATES = frozenset`, `SHA256_PATTERN = re.compile` |
| [resilience](modules/resilience.md) | `sys.path.insert` |
| [run](modules/run.md) | `sys.path.insert`, `RETRYABLE_STATUSES = frozenset` |
| [seal](modules/seal.md) | `sys.path.insert` |
| [seed](modules/seed.md) | `sys.path.insert` |
| [export_acceptance_artifacts](modules/export_acceptance_artifacts.md) | `sys.path.insert` |
| [seed_adoption_env](modules/seed_adoption_env.md) | `NAME = re.compile` |

## Factory / wiring

<!-- Heuristic, name-based detection of app-factory / wiring functions. -->

| Function | Kind | Module |
|----------|------|--------|
| `create_agent_assignment` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_model_binding` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_model_catalog_entry` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_project_update` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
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
| `create_outbound_webhook_target` | factory | [outbound_webhooks](modules/outbound_webhooks.md) |
| `create_plan_share` | factory | [plan_shares](modules/plan_shares.md) |
| `create_initiative` | factory | [projects](modules/projects.md) |
| `create_project` | factory | [projects](modules/projects.md) |
| `create_project_milestone` | factory | [projects](modules/projects.md) |
| `create_project_release` | factory | [projects](modules/projects.md) |
| `create_project_update` | factory | [projects](modules/projects.md) |
| `create_request_source_link` | factory | [request_sources](modules/request_sources.md) |
| `create_saved_view` | factory | [saved_views](modules/saved_views.md) |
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
| `create_lanes` | factory | [test_iteration_dispatch](modules/test_iteration_dispatch.md) |
| `setup` | wiring | [test_iteration_publish](modules/test_iteration_publish.md) |
| `create_empty_project_as_owner` | factory | [test_managed_authority](modules/test_managed_authority.md) |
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
