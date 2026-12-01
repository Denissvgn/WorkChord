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
29. [cli_server_acceptance](modules/cli_server_acceptance.md)
30. [commands](modules/commands.md)
31. [database_config](modules/database_config.md)
32. [config](modules/config.md)
33. [authority](modules/authority.md)
34. [database_migration_manifest](modules/database_migration_manifest.md)
35. [database_migration_cutover](modules/database_migration_cutover.md)
36. [cli_cutover](modules/cli_cutover.md)
37. [database_migration_closeout](modules/database_migration_closeout.md)
38. [cli_closeout](modules/cli_closeout.md)
39. [project_identity](modules/project_identity.md)
40. [allocation_identity](modules/allocation_identity.md)
41. [20260928_0001_initial_schema](modules/20260928_0001_initial_schema.md)
42. [20260930_0002_profile_capacity](modules/20260930_0002_profile_capacity.md)
43. [20260930_0003_delivery_dependencies](modules/20260930_0003_delivery_dependencies.md)
44. [20260930_0004_discussion](modules/20260930_0004_discussion.md)
45. [20261003_0005_native_connections](modules/20261003_0005_native_connections.md)
46. [20261004_0006_delivery_observations](modules/20261004_0006_delivery_observations.md)
47. [20261004_0007_execution_usage](modules/20261004_0007_execution_usage.md)
48. [20261007_0008_time_entries](modules/20261007_0008_time_entries.md)
49. [20261008_0009_project_identity](modules/20261008_0009_project_identity.md)
50. [20261009_0010_allocation_identity](modules/20261009_0010_allocation_identity.md)
51. [20261009_0011_profile_identity](modules/20261009_0011_profile_identity.md)
52. [20261111_0012_session_work_profile](modules/20261111_0012_session_work_profile.md)
53. [20261111_0013_local_comment_authors](modules/20261111_0013_local_comment_authors.md)
54. [20261115_0014_observer_sessions](modules/20261115_0014_observer_sessions.md)
55. [20261116_0015_agdash_link_provider](modules/20261116_0015_agdash_link_provider.md)
56. [20261116_0016_runtime_observations](modules/20261116_0016_runtime_observations.md)
57. [20261116_0017_run_harness_session](modules/20261116_0017_run_harness_session.md)
58. [20261120_0018_review_provenance](modules/20261120_0018_review_provenance.md)
59. [20261121_0019_execution_planning_window](modules/20261121_0019_execution_planning_window.md)
60. [20261121_0020_annual_calendar_coverage](modules/20261121_0020_annual_calendar_coverage.md)
61. [20261124_0021_maintenance_windows](modules/20261124_0021_maintenance_windows.md)
62. [20261124_0022_capacity_adjustments](modules/20261124_0022_capacity_adjustments.md)
63. [20261124_0023_task_replacements](modules/20261124_0023_task_replacements.md)
64. [20261124_0024_delivery_dependency_target_branch](modules/20261124_0024_delivery_dependency_target_branch.md)
65. [20261126_0025_catalog_local_first](modules/20261126_0025_catalog_local_first.md)
66. [20261126_0026_review_record_kind](modules/20261126_0026_review_record_kind.md)
67. [20261126_0027_task_postponements](modules/20261126_0027_task_postponements.md)
68. [20261126_0028_team_runtime_identity](modules/20261126_0028_team_runtime_identity.md)
69. [20261126_0029_catalog_effort](modules/20261126_0029_catalog_effort.md)
70. [20261127_0030_task_supersession](modules/20261127_0030_task_supersession.md)
71. [20261127_0031_routing_qualification_keys](modules/20261127_0031_routing_qualification_keys.md)
72. [20261127_0032_routing_calibration_contracts](modules/20261127_0032_routing_calibration_contracts.md)
73. [20261127_0033_project_routing_conflict_mode](modules/20261127_0033_project_routing_conflict_mode.md)
74. [query_limits](modules/query_limits.md)
75. [refusal_next_steps](modules/refusal_next_steps.md)
76. [runtime_telemetry](modules/runtime_telemetry.md)
77. [database_runtime](modules/database_runtime.md)
78. [app_maintenance](modules/app_maintenance.md)
79. [mutation_versions](modules/mutation_versions.md)
80. [schemas_agent_connect](modules/schemas_agent_connect.md)
81. [schemas_agent_planning](modules/schemas_agent_planning.md)
82. [agent_skill_bundle](modules/agent_skill_bundle.md)
83. [agent_team_setup](modules/agent_team_setup.md)
84. [schemas_autonomy](modules/schemas_autonomy.md)
85. [schemas_common](modules/schemas_common.md)
86. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
87. [delivery_metrics](modules/delivery_metrics.md)
88. [schemas_execution_usage](modules/schemas_execution_usage.md)
89. [schemas_github](modules/schemas_github.md)
90. [import_review](modules/import_review.md)
91. [schemas_intake](modules/schemas_intake.md)
92. [schemas_label](modules/schemas_label.md)
93. [schemas_maintenance](modules/schemas_maintenance.md)
94. [manual_provenance](modules/manual_provenance.md)
95. [schemas_plan_share](modules/schemas_plan_share.md)
96. [planning_inputs](modules/planning_inputs.md)
97. [schemas_calendar](modules/schemas_calendar.md)
98. [schemas_review_evidence](modules/schemas_review_evidence.md)
99. [schemas_saved_view](modules/schemas_saved_view.md)
100. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
101. [schemas_session](modules/schemas_session.md)
102. [snapshot](modules/snapshot.md)
103. [schemas_system_settings](modules/schemas_system_settings.md)
104. [schemas_email_settings](modules/schemas_email_settings.md)
105. [schemas_task_domain](modules/schemas_task_domain.md)
106. [schemas_task_replacement](modules/schemas_task_replacement.md)
107. [task_routing](modules/task_routing.md)
108. [schemas_task_brief](modules/schemas_task_brief.md)
109. [schemas_llm](modules/schemas_llm.md)
110. [schemas_team](modules/schemas_team.md)
111. [schemas_template](modules/schemas_template.md)
112. [schemas_time_entry](modules/schemas_time_entry.md)
113. [time_report](modules/time_report.md)
114. [schemas_work_metrics](modules/schemas_work_metrics.md)
115. [schemas_iteration](modules/schemas_iteration.md)
116. [schemas_project](modules/schemas_project.md)
117. [schemas_release](modules/schemas_release.md)
118. [security](modules/security.md)
119. [server_features](modules/server_features.md)
120. [agent_routing_policy](modules/agent_routing_policy.md)
121. [agent_routing](modules/agent_routing.md)
122. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
123. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
124. [agent_routing_rollout](modules/agent_routing_rollout.md)
125. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
126. [routers_agent_connect](modules/routers_agent_connect.md)
127. [agent_team_credentials](modules/agent_team_credentials.md)
128. [bounded_scope_reads](modules/bounded_scope_reads.md)
129. [import_review_service](modules/import_review_service.md)
130. [language_service](modules/language_service.md)
131. [plan_checkpoints](modules/plan_checkpoints.md)
132. [planning_input_context](modules/planning_input_context.md)
133. [planning_issues](modules/planning_issues.md)
134. [scheduling_rules_service](modules/scheduling_rules_service.md)
135. [upgrade_service](modules/upgrade_service.md)
136. [upgrade](modules/upgrade.md)
137. [settings_read](modules/settings_read.md)
138. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
139. [sql_semantics](modules/sql_semantics.md)
140. [exceptions](modules/exceptions.md)
141. [github_links](modules/github_links.md)
142. [text_similarity](modules/text_similarity.md)
143. [time](modules/time.md)
144. [observability](modules/observability.md)
145. [app_database](modules/app_database.md)
146. [models_autonomy](modules/models_autonomy.md)
147. [models_calendar](modules/models_calendar.md)
148. [models_capacity](modules/models_capacity.md)
149. [models_database_migration](modules/models_database_migration.md)
150. [models_delivery_dependency](modules/models_delivery_dependency.md)
151. [models_discussion](modules/models_discussion.md)
152. [models_execution_usage](modules/models_execution_usage.md)
153. [models_external_link](modules/models_external_link.md)
154. [models_github](modules/models_github.md)
155. [models_identity](modules/models_identity.md)
156. [models_iteration](modules/models_iteration.md)
157. [models_label](modules/models_label.md)
158. [models_maintenance](modules/models_maintenance.md)
159. [native_connection](modules/native_connection.md)
160. [models_outbound_webhook](modules/models_outbound_webhook.md)
161. [models_plan_share](modules/models_plan_share.md)
162. [models_release](modules/models_release.md)
163. [models_project](modules/models_project.md)
164. [models_request_source](modules/models_request_source.md)
165. [models_routing_calibration](modules/models_routing_calibration.md)
166. [models_routing_qualification](modules/models_routing_qualification.md)
167. [models_runtime_observation](modules/models_runtime_observation.md)
168. [models_saved_view](modules/models_saved_view.md)
169. [models_system_settings](modules/models_system_settings.md)
170. [models_task](modules/models_task.md)
171. [recovery](modules/recovery.md)
172. [models_task_brief](modules/models_task_brief.md)
173. [models_task_postponement](modules/models_task_postponement.md)
174. [models_task_replacement](modules/models_task_replacement.md)
175. [task_status_log](modules/task_status_log.md)
176. [team_member](modules/team_member.md)
177. [models_agent](modules/models_agent.md)
178. [delivery_observation](modules/delivery_observation.md)
179. [models_template](modules/models_template.md)
180. [models_time_entry](modules/models_time_entry.md)
181. [models_triage](modules/models_triage.md)
182. [user_session](modules/user_session.md)
183. [models___init__](modules/models___init__.md)
184. [catalog](modules/catalog.md)
185. [database_migration_canonical](modules/database_migration_canonical.md)
186. [source](modules/source.md)
187. [transfer](modules/transfer.md)
188. [cli_database_migration](modules/cli_database_migration.md)
189. [database_migration___init__](modules/database_migration___init__.md)
190. [migrations_env](modules/migrations_env.md)
191. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
192. [calendar_rules](modules/calendar_rules.md)
193. [calendar_service](modules/calendar_service.md)
194. [calendars](modules/calendars.md)
195. [capacity_adjustments](modules/capacity_adjustments.md)
196. [capacity_service](modules/capacity_service.md)
197. [routers_capacity](modules/routers_capacity.md)
198. [delivery_dependency_service](modules/delivery_dependency_service.md)
199. [delivery_metrics_service](modules/delivery_metrics_service.md)
200. [dependency_order](modules/dependency_order.md)
201. [discussion_service](modules/discussion_service.md)
202. [execution_planning_window](modules/execution_planning_window.md)
203. [allocation_removal](modules/allocation_removal.md)
204. [identity_service](modules/identity_service.md)
205. [import_planning_service](modules/import_planning_service.md)
206. [iteration_date_move](modules/iteration_date_move.md)
207. [iteration_service](modules/iteration_service.md)
208. [iterations](modules/iterations.md)
209. [label_service](modules/label_service.md)
210. [labels](modules/labels.md)
211. [manual_provenance_service](modules/manual_provenance_service.md)
212. [native_session_service](modules/native_session_service.md)
213. [saved_view_service](modules/saved_view_service.md)
214. [session_service](modules/session_service.md)
215. [http_authority](modules/http_authority.md)
216. [routers_identity](modules/routers_identity.md)
217. [saved_views](modules/saved_views.md)
218. [routers_session](modules/routers_session.md)
219. [task_brief_service](modules/task_brief_service.md)
220. [task_context_revision_service](modules/task_context_revision_service.md)
221. [task_display_state](modules/task_display_state.md)
222. [task_domain_service](modules/task_domain_service.md)
223. [task_hierarchy_service](modules/task_hierarchy_service.md)
224. [task_postponement_service](modules/task_postponement_service.md)
225. [task_reactivation_service](modules/task_reactivation_service.md)
226. [task_recovery_service](modules/task_recovery_service.md)
227. [task_replacement_service](modules/task_replacement_service.md)
228. [task_routing_service](modules/task_routing_service.md)
229. [task_timeline_service](modules/task_timeline_service.md)
230. [team_service](modules/team_service.md)
231. [routers_team](modules/routers_team.md)
232. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
233. [snapshot_service](modules/snapshot_service.md)
234. [plan_share_service](modules/plan_share_service.md)
235. [plan_shares](modules/plan_shares.md)
236. [template_service](modules/template_service.md)
237. [templates](modules/templates.md)
238. [time_entry_service](modules/time_entry_service.md)
239. [time_report_service](modules/time_report_service.md)
240. [services_work_metrics](modules/services_work_metrics.md)
241. [capacity_transfers](modules/capacity_transfers.md)
242. [import_parser](modules/import_parser.md)
243. [url_policy](modules/url_policy.md)
244. [schemas_external_link](modules/schemas_external_link.md)
245. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
246. [schemas_request_source](modules/schemas_request_source.md)
247. [review_provenance](modules/review_provenance.md)
248. [system_settings_service](modules/system_settings_service.md)
249. [routers_system_settings](modules/routers_system_settings.md)
250. [email_settings_service](modules/email_settings_service.md)
251. [routers_email_settings](modules/routers_email_settings.md)
252. [notification_service](modules/notification_service.md)
253. [outbound_webhook_service](modules/outbound_webhook_service.md)
254. [worker](modules/worker.md)
255. [outbound_webhooks](modules/outbound_webhooks.md)
256. [external_link_service](modules/external_link_service.md)
257. [github_status_service](modules/github_status_service.md)
258. [github_reconciliation_service](modules/github_reconciliation_service.md)
259. [request_source_service](modules/request_source_service.md)
260. [request_sources](modules/request_sources.md)
261. [project_service](modules/project_service.md)
262. [task_status_service](modules/task_status_service.md)
263. [source_link_policy](modules/source_link_policy.md)
264. [schemas_task](modules/schemas_task.md)
265. [schemas_gantt](modules/schemas_gantt.md)
266. [schemas_task_postponement](modules/schemas_task_postponement.md)
267. [task_detail](modules/task_detail.md)
268. [schemas_triage](modules/schemas_triage.md)
269. [schemas___init__](modules/schemas___init__.md)
270. [schemas_agent](modules/schemas_agent.md)
271. [agent_run_read](modules/agent_run_read.md)
272. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
273. [agent_readiness](modules/agent_readiness.md)
274. [llm_service](modules/llm_service.md)
275. [runtime_observation_service](modules/runtime_observation_service.md)
276. [task_detail_service](modules/task_detail_service.md)
277. [task_import_service](modules/task_import_service.md)
278. [task_service](modules/task_service.md)
279. [export](modules/export.md)
280. [snapshots](modules/snapshots.md)
281. [agent_routing_observability](modules/agent_routing_observability.md)
282. [agent_service](modules/agent_service.md)
283. [iteration_publish](modules/iteration_publish.md)
284. [iteration_dispatch](modules/iteration_dispatch.md)
285. [iteration_supervisor](modules/iteration_supervisor.md)
286. [agent_skill_bundles](modules/agent_skill_bundles.md)
287. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
288. [agent_routing_service](modules/agent_routing_service.md)
289. [agent_team_setup_service](modules/agent_team_setup_service.md)
290. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
291. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
292. [execution_reconciliation](modules/execution_reconciliation.md)
293. [execution_usage_service](modules/execution_usage_service.md)
294. [routers_task_domain](modules/routers_task_domain.md)
295. [delivery_dependencies](modules/delivery_dependencies.md)
296. [routers_discussion](modules/routers_discussion.md)
297. [time_entries](modules/time_entries.md)
298. [agent_run_read_service](modules/agent_run_read_service.md)
299. [github_status_automation_service](modules/github_status_automation_service.md)
300. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
301. [maintenance_window_service](modules/maintenance_window_service.md)
302. [maintenance_windows](modules/maintenance_windows.md)
303. [release_service](modules/release_service.md)
304. [projects](modules/projects.md)
305. [services_review_evidence](modules/services_review_evidence.md)
306. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
307. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
308. [scheduler_service](modules/scheduler_service.md)
309. [routers_gantt](modules/routers_gantt.md)
310. [routers_llm](modules/routers_llm.md)
311. [agent_planning_service](modules/agent_planning_service.md)
312. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
313. [retained_planning_output](modules/retained_planning_output.md)
314. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
315. [tasks](modules/tasks.md)
316. [triage_service](modules/triage_service.md)
317. [routers_triage](modules/routers_triage.md)
318. [agent_work_service](modules/agent_work_service.md)
319. [mcp_agent_tools](modules/mcp_agent_tools.md)
320. [mcp_server](modules/mcp_server.md)
321. [routers_agent](modules/routers_agent.md)
322. [routers_agent_planning](modules/routers_agent_planning.md)
323. [agent_catalog](modules/agent_catalog.md)
324. [github_webhook_service](modules/github_webhook_service.md)
325. [routers_github](modules/routers_github.md)
326. [web_intake_service](modules/web_intake_service.md)
327. [routers_intake](modules/routers_intake.md)
328. [app_main](modules/app_main.md)
329. [routers___init__](modules/routers___init__.md)
330. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
331. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
332. [test_server_acceptance](modules/test_server_acceptance.md)
333. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
334. [test_work_package_service](modules/test_work_package_service.md)
335. [test_database_configuration](modules/test_database_configuration.md)
336. [test_deployment_topology](modules/test_deployment_topology.md)
337. [test_observability](modules/test_observability.md)
338. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
339. [test_query_boundaries](modules/test_query_boundaries.md)
340. [test_runtime_policy](modules/test_runtime_policy.md)
341. [test_schema_behavior](modules/test_schema_behavior.md)
342. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
343. [test_cutover_evidence](modules/test_cutover_evidence.md)
344. [test_documentation_boundary](modules/test_documentation_boundary.md)
345. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
346. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
347. [test_source_preflight](modules/test_source_preflight.md)
348. [test_transfer_catalog](modules/test_transfer_catalog.md)
349. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
350. [0001_wave0_probe](modules/0001_wave0_probe.md)
351. [test_allocation_identity](modules/test_allocation_identity.md)
352. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
353. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
354. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
355. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
356. [test_initial_schema](modules/test_initial_schema.md)
357. [test_profile_identity](modules/test_profile_identity.md)
358. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
359. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
360. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
361. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
362. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
363. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
364. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
365. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
366. [test_android_cleanup](modules/test_android_cleanup.md)
367. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
368. [test_load_tooling](modules/test_load_tooling.md)
369. [test_local_baseline](modules/test_local_baseline.md)
370. [test_routing_evidence](modules/test_routing_evidence.md)
371. [support_database](modules/support_database.md)
372. [database_shards](modules/database_shards.md)
373. [delivery](modules/delivery.md)
374. [factories](modules/factories.md)
375. [faults](modules/faults.md)
376. [iteration_cli_child](modules/iteration_cli_child.md)
377. [runtime_peer](modules/runtime_peer.md)
378. [schema](modules/schema.md)
379. [support___init__](modules/support___init__.md)
380. [conftest](modules/conftest.md)
381. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
382. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
383. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
384. [test_project_identity](modules/test_project_identity.md)
385. [test_project_identity_scope](modules/test_project_identity_scope.md)
386. [test_populated_history_migration](modules/test_populated_history_migration.md)
387. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
388. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
389. [transactions](modules/transactions.md)
390. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
391. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
392. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
393. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
394. [test_agent_routing_data](modules/test_agent_routing_data.md)
395. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
396. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
397. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
398. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
399. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
400. [test_agent_routing_service](modules/test_agent_routing_service.md)
401. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
402. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
403. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
404. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
405. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
406. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
407. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
408. [test_authority_migrations](modules/test_authority_migrations.md)
409. [test_capacity_contract](modules/test_capacity_contract.md)
410. [test_client_contract](modules/test_client_contract.md)
411. [test_database_harness](modules/test_database_harness.md)
412. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
413. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
414. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
415. [test_agent_team_setup](modules/test_agent_team_setup.md)
416. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
417. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
418. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
419. [test_analytics_scopes](modules/test_analytics_scopes.md)
420. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
421. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
422. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
423. [test_deployment_configuration](modules/test_deployment_configuration.md)
424. [test_deployment_record](modules/test_deployment_record.md)
425. [test_effective_deferral](modules/test_effective_deferral.md)
426. [test_execution_usage](modules/test_execution_usage.md)
427. [test_execution_working_dates](modules/test_execution_working_dates.md)
428. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
429. [test_github_reconciliation](modules/test_github_reconciliation.md)
430. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
431. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
432. [test_intake_source_link](modules/test_intake_source_link.md)
433. [test_iteration_hooks](modules/test_iteration_hooks.md)
434. [test_iteration_profiles](modules/test_iteration_profiles.md)
435. [test_iteration_publish](modules/test_iteration_publish.md)
436. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
437. [test_managed_authority](modules/test_managed_authority.md)
438. [test_allocation_recovery](modules/test_allocation_recovery.md)
439. [test_assignment_paging](modules/test_assignment_paging.md)
440. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
441. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
442. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
443. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
444. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
445. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
446. [test_metric_matches](modules/test_metric_matches.md)
447. [test_mobile_contract](modules/test_mobile_contract.md)
448. [test_mutation_versions](modules/test_mutation_versions.md)
449. [test_native_connections](modules/test_native_connections.md)
450. [test_observer_sessions](modules/test_observer_sessions.md)
451. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
452. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
453. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
454. [test_person_run_reads](modules/test_person_run_reads.md)
455. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
456. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
457. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
458. [test_plan_shares](modules/test_plan_shares.md)
459. [test_planning_input_context](modules/test_planning_input_context.md)
460. [test_planning_issues](modules/test_planning_issues.md)
461. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
462. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
463. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
464. [test_process_roles](modules/test_process_roles.md)
465. [test_profile_capacity](modules/test_profile_capacity.md)
466. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
467. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
468. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
469. [test_project_review_policy](modules/test_project_review_policy.md)
470. [test_project_working_timezone](modules/test_project_working_timezone.md)
471. [test_readiness_detail](modules/test_readiness_detail.md)
472. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
473. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
474. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
475. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
476. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
477. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
478. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
479. [test_runtime_observations](modules/test_runtime_observations.md)
480. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
481. [test_saved_view_service](modules/test_saved_view_service.md)
482. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
483. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
484. [test_maintenance_window](modules/test_maintenance_window.md)
485. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
486. [test_schedule_working_date](modules/test_schedule_working_date.md)
487. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
488. [test_server_features](modules/test_server_features.md)
489. [test_settings_read_access](modules/test_settings_read_access.md)
490. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
491. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
492. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
493. [test_task_domain](modules/test_task_domain.md)
494. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
495. [test_delivery_metrics](modules/test_delivery_metrics.md)
496. [test_human_work_queries](modules/test_human_work_queries.md)
497. [test_task_discussion](modules/test_task_discussion.md)
498. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
499. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
500. [test_task_pagination](modules/test_task_pagination.md)
501. [test_task_postponement](modules/test_task_postponement.md)
502. [test_planning_read_models](modules/test_planning_read_models.md)
503. [test_task_reactivation](modules/test_task_reactivation.md)
504. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
505. [test_task_supersession](modules/test_task_supersession.md)
506. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
507. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
508. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
509. [test_review_provenance](modules/test_review_provenance.md)
510. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
511. [test_capacity_transfers](modules/test_capacity_transfers.md)
512. [test_current_workload_transport](modules/test_current_workload_transport.md)
513. [test_iteration_date_move](modules/test_iteration_date_move.md)
514. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
515. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
516. [test_routing_preview_size](modules/test_routing_preview_size.md)
517. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
518. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
519. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
520. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
521. [test_execution_planning_window](modules/test_execution_planning_window.md)
522. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
523. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
524. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
525. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
526. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
527. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
528. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
529. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
530. [test_task_replacement](modules/test_task_replacement.md)
531. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
532. [test_team_topology_read](modules/test_team_topology_read.md)
533. [test_terminal_task_states](modules/test_terminal_task_states.md)
534. [test_time_entries](modules/test_time_entries.md)
535. [test_time_reports](modules/test_time_reports.md)
536. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
537. [test_unused_allocation](modules/test_unused_allocation.md)
538. [test_verification_preview_history](modules/test_verification_preview_history.md)
539. [test_verifier_presence](modules/test_verifier_presence.md)
540. [test_work_correctness](modules/test_work_correctness.md)
541. [test_work_delivery_links](modules/test_work_delivery_links.md)
542. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
543. [single-page-toolbar](modules/single-page-toolbar.md)
544. [eslint.config](modules/eslint.config.md)
545. [check-bundle-budget](modules/check-bundle-budget.md)
546. [check-query-feedback](modules/check-query-feedback.md)
547. [check-tailwind-classes](modules/check-tailwind-classes.md)
548. [check-task-selection-layout](modules/check-task-selection-layout.md)
549. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
550. [find-unused-exports](modules/find-unused-exports.md)
551. [Checkbox](modules/Checkbox.md)
552. [CollapsibleSection](modules/CollapsibleSection.md)
553. [DisabledReason](modules/DisabledReason.md)
554. [Input](modules/Input.md)
555. [Input.test](modules/Input.test.md)
556. [Select](modules/Select.md)
557. [Textarea](modules/Textarea.md)
558. [buttonStyles](modules/buttonStyles.md)
559. [Button](modules/Button.md)
560. [Button.test](modules/Button.test.md)
561. [ButtonLink](modules/ButtonLink.md)
562. [ButtonLink.test](modules/ButtonLink.test.md)
563. [dialogLayer](modules/dialogLayer.md)
564. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
565. [Modal](modules/Modal.md)
566. [ConfirmDialog](modules/ConfirmDialog.md)
567. [formControlLabels.test](modules/formControlLabels.test.md)
568. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
569. [leaveGuardBypass](modules/leaveGuardBypass.md)
570. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
571. [useConfirmDialog](modules/useConfirmDialog.md)
572. [LiveWindowStatus](modules/LiveWindowStatus.md)
573. [WorkFreshness](modules/WorkFreshness.md)
574. [toast](modules/toast.md)
575. [ToastProvider](modules/ToastProvider.md)
576. [ToastProvider.test](modules/ToastProvider.test.md)
577. [unscheduledReason](modules/unscheduledReason.md)
578. [UnscheduledTasks](modules/UnscheduledTasks.md)
579. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
580. [LabelChip](modules/LabelChip.md)
581. [BrandMark](modules/BrandMark.md)
582. [ScopePicker](modules/ScopePicker.md)
583. [commandMenuEvents](modules/commandMenuEvents.md)
584. [setupGuideEvents](modules/setupGuideEvents.md)
585. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
586. [projectPortfolio](modules/projectPortfolio.md)
587. [AccessKeysSummary](modules/AccessKeysSummary.md)
588. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
589. [ConstraintsPanel](modules/ConstraintsPanel.md)
590. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
591. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
592. [WithheldValuesNote](modules/WithheldValuesNote.md)
593. [protectedQueryKeys](modules/protectedQueryKeys.md)
594. [settingsFieldLabels](modules/settingsFieldLabels.md)
595. [sharedUnlock](modules/sharedUnlock.md)
596. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
597. [AssigneeSelect](modules/AssigneeSelect.md)
598. [claimTime](modules/claimTime.md)
599. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
600. [SortableTaskItem](modules/SortableTaskItem.md)
601. [TaskCreateSections](modules/TaskCreateSections.md)
602. [TaskViewOptions](modules/TaskViewOptions.md)
603. [taskDraftStorage](modules/taskDraftStorage.md)
604. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
605. [taskRowValues](modules/taskRowValues.md)
606. [taskViewSession](modules/taskViewSession.md)
607. [useDraftDismissal](modules/useDraftDismissal.md)
608. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
609. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
610. [useTaskSelection](modules/useTaskSelection.md)
611. [ModelBindings](modules/ModelBindings.md)
612. [directoryModel](modules/directoryModel.md)
613. [directoryModel.test](modules/directoryModel.test.md)
614. [FilterBar](modules/FilterBar.md)
615. [InlineEmptyState](modules/InlineEmptyState.md)
616. [MasterProgress](modules/MasterProgress.md)
617. [MasterProgress.test](modules/MasterProgress.test.md)
618. [OverflowMenu](modules/OverflowMenu.md)
619. [PageLayout](modules/PageLayout.md)
620. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
621. [PageToolbar](modules/PageToolbar.md)
622. [PageToolbar.test](modules/PageToolbar.test.md)
623. [SectionCard](modules/SectionCard.md)
624. [SegmentedControl](modules/SegmentedControl.md)
625. [Select.test](modules/Select.test.md)
626. [SlideOverDrawer](modules/SlideOverDrawer.md)
627. [StickyRail](modules/StickyRail.md)
628. [ViewSwitch](modules/ViewSwitch.md)
629. [index](modules/index.md)
630. [tone](modules/tone.md)
631. [projectStatusStyles](modules/projectStatusStyles.md)
632. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
633. [Pill](modules/Pill.md)
634. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
635. [tone.test](modules/tone.test.md)
636. [agentDispatch](modules/agentDispatch.md)
637. [taskRowParts](modules/taskRowParts.md)
638. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
639. [connectAgent](modules/connectAgent.md)
640. [manifestLocations](modules/manifestLocations.md)
641. [manifestLocations.test](modules/manifestLocations.test.md)
642. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
643. [AgentTeamStepList](modules/AgentTeamStepList.md)
644. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
645. [statusScopes](modules/statusScopes.md)
646. [statusScopes.test](modules/statusScopes.test.md)
647. [firstRunSteps](modules/firstRunSteps.md)
648. [getStartedVisibility](modules/getStartedVisibility.md)
649. [sampleProject.fixture](modules/sampleProject.fixture.md)
650. [sampleProjectStore](modules/sampleProjectStore.md)
651. [setupReturn](modules/setupReturn.md)
652. [accountMenuRow](modules/accountMenuRow.md)
653. [credentialRemount](modules/credentialRemount.md)
654. [identityContext](modules/identityContext.md)
655. [useProjectEditAccess](modules/useProjectEditAccess.md)
656. [mutationFeedback](modules/mutationFeedback.md)
657. [overviewTaskThread](modules/overviewTaskThread.md)
658. [planningMasters_masters](modules/planningMasters_masters.md)
659. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
660. [planningReturn](modules/planningReturn.md)
661. [planCheckpoints](modules/planCheckpoints.md)
662. [planCheckpoints.test](modules/planCheckpoints.test.md)
663. [planningTaskIssues](modules/planningTaskIssues.md)
664. [atRiskReasons](modules/atRiskReasons.md)
665. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
666. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
667. [scheduleEvidence](modules/scheduleEvidence.md)
668. [useIterationPanels](modules/useIterationPanels.md)
669. [scopeStore](modules/scopeStore.md)
670. [taskTransitions](modules/taskTransitions.md)
671. [taskTransitions.test](modules/taskTransitions.test.md)
672. [useLiveWindow](modules/useLiveWindow.md)
673. [workQueryFreshness](modules/workQueryFreshness.md)
674. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
675. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
676. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
677. [emptyStates](modules/emptyStates.md)
678. [emptyStates.test](modules/emptyStates.test.md)
679. [firstRun](modules/firstRun.md)
680. [landing.en](modules/landing.en.md)
681. [landing.ru](modules/landing.ru.md)
682. [literals.ru](modules/literals.ru.md)
683. [pagination](modules/pagination.md)
684. [plan.ru](modules/plan.ru.md)
685. [planSchedule](modules/planSchedule.md)
686. [planWork](modules/planWork.md)
687. [planningInputMessages](modules/planningInputMessages.md)
688. [surfaces.ru](modules/surfaces.ru.md)
689. [teamwork.en](modules/teamwork.en.md)
690. [teamwork.ru](modules/teamwork.ru.md)
691. [timeEntries](modules/timeEntries.md)
692. [resources.en](modules/resources.en.md)
693. [agentDispatch.test](modules/agentDispatch.test.md)
694. [englishNames.test](modules/englishNames.test.md)
695. [i18n](modules/i18n.md)
696. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
697. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
698. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
699. [triageUtils](modules/triageUtils.md)
700. [StatusPill](modules/StatusPill.md)
701. [TriageToolbar](modules/TriageToolbar.md)
702. [dateLocale](modules/dateLocale.md)
703. [InteractiveCalendar](modules/InteractiveCalendar.md)
704. [formatsAndWording.test](modules/formatsAndWording.test.md)
705. [planWork.test](modules/planWork.test.md)
706. [resources.ru](modules/resources.ru.md)
707. [i18n.test](modules/i18n.test.md)
708. [russianNames.test](modules/russianNames.test.md)
709. [schedulingDisplay](modules/schedulingDisplay.md)
710. [seedDisplay](modules/seedDisplay.md)
711. [SavedViewsControl](modules/SavedViewsControl.md)
712. [seedDisplay.test](modules/seedDisplay.test.md)
713. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
714. [destinations](modules/destinations.md)
715. [legacyPaths](modules/legacyPaths.md)
716. [LegacyRedirect](modules/LegacyRedirect.md)
717. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
718. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
719. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
720. [routeModules](modules/routeModules.md)
721. [DocumentMetadata](modules/DocumentMetadata.md)
722. [destinations.test](modules/destinations.test.md)
723. [helpContexts](modules/helpContexts.md)
724. [helpContexts.test](modules/helpContexts.test.md)
725. [scopeParams](modules/scopeParams.md)
726. [namedIteration](modules/namedIteration.md)
727. [namedIteration.test](modules/namedIteration.test.md)
728. [workScope](modules/workScope.md)
729. [useScopeLink](modules/useScopeLink.md)
730. [Breadcrumbs](modules/Breadcrumbs.md)
731. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
732. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
733. [PlanReturnBar](modules/PlanReturnBar.md)
734. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
735. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
736. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
737. [SetupReturnBar](modules/SetupReturnBar.md)
738. [useScopeLink.test](modules/useScopeLink.test.md)
739. [workScope.test](modules/workScope.test.md)
740. [scopeParams.check.test](modules/scopeParams.check.test.md)
741. [workspaces](modules/workspaces.md)
742. [workspaces.test](modules/workspaces.test.md)
743. [LandingPage](modules/LandingPage.md)
744. [NotFoundPage](modules/NotFoundPage.md)
745. [healthService](modules/healthService.md)
746. [SystemHealthPanel](modules/SystemHealthPanel.md)
747. [iterationStore](modules/iterationStore.md)
748. [iterationStore.test](modules/iterationStore.test.md)
749. [themeStore](modules/themeStore.md)
750. [BareLayout](modules/BareLayout.md)
751. [colorRoles.test](modules/colorRoles.test.md)
752. [planning-masters.test](modules/planning-masters.test.md)
753. [accessibilityInvariants](modules/accessibilityInvariants.md)
754. [modelAwareRouting](modules/modelAwareRouting.md)
755. [taskDetail](modules/taskDetail.md)
756. [lintRules.test](modules/lintRules.test.md)
757. [pageChrome](modules/pageChrome.md)
758. [renderWithProviders](modules/renderWithProviders.md)
759. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
760. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
761. [BareLayout.test](modules/BareLayout.test.md)
762. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
763. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
764. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
765. [FilterBar.test](modules/FilterBar.test.md)
766. [OverflowMenu.test](modules/OverflowMenu.test.md)
767. [PageLayout.test](modules/PageLayout.test.md)
768. [ViewSwitch.test](modules/ViewSwitch.test.md)
769. [LandingPage.test](modules/LandingPage.test.md)
770. [renderWithProviders.test](modules/renderWithProviders.test.md)
771. [routeRegistry](modules/routeRegistry.md)
772. [setup](modules/setup.md)
773. [types_agent](modules/types_agent.md)
774. [analyticsScope](modules/analyticsScope.md)
775. [types_calendar](modules/types_calendar.md)
776. [deliveryMetrics](modules/deliveryMetrics.md)
777. [emailSettings](modules/emailSettings.md)
778. [executionUsage](modules/executionUsage.md)
779. [types_gantt](modules/types_gantt.md)
780. [types_github](modules/types_github.md)
781. [types_iteration](modules/types_iteration.md)
782. [types_label](modules/types_label.md)
783. [outboundWebhook](modules/outboundWebhook.md)
784. [types_project](modules/types_project.md)
785. [types_release](modules/types_release.md)
786. [requestSource](modules/requestSource.md)
787. [savedView](modules/savedView.md)
788. [schedulingRules](modules/schedulingRules.md)
789. [EffortModifierCard](modules/EffortModifierCard.md)
790. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
791. [SchedulingPassCard](modules/SchedulingPassCard.md)
792. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
793. [systemSettings](modules/systemSettings.md)
794. [types_task](modules/types_task.md)
795. [types_team](modules/types_team.md)
796. [types_template](modules/types_template.md)
797. [types_triage](modules/types_triage.md)
798. [workMetrics](modules/workMetrics.md)
799. [agentAccess](modules/agentAccess.md)
800. [useAgentAccess](modules/useAgentAccess.md)
801. [apiError](modules/apiError.md)
802. [QueryState](modules/QueryState.md)
803. [taskEditorContract](modules/taskEditorContract.md)
804. [TaskBriefEditor](modules/TaskBriefEditor.md)
805. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
806. [TriageDraftPreview](modules/TriageDraftPreview.md)
807. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
808. [mutationFeedback.test](modules/mutationFeedback.test.md)
809. [adminAccess](modules/adminAccess.md)
810. [OperatorIdentityNotice](modules/OperatorIdentityNotice.md)
811. [useAdminAccess](modules/useAdminAccess.md)
812. [api](modules/api.md)
813. [identityService](modules/identityService.md)
814. [NativeConnectionPage](modules/NativeConnectionPage.md)
815. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
816. [adminAccessService](modules/adminAccessService.md)
817. [AdminAccessPanel](modules/AdminAccessPanel.md)
818. [AdminAccessGate](modules/AdminAccessGate.md)
819. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
820. [agentService](modules/agentService.md)
821. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
822. [useWaitingAgents](modules/useWaitingAgents.md)
823. [agentService.test](modules/agentService.test.md)
824. [deliveryMetricsService](modules/deliveryMetricsService.md)
825. [discussionService](modules/discussionService.md)
826. [emailSettingsService](modules/emailSettingsService.md)
827. [executionUsageService](modules/executionUsageService.md)
828. [ganttService](modules/ganttService.md)
829. [githubService](modules/githubService.md)
830. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
831. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
832. [labelService](modules/labelService.md)
833. [LabelSelector](modules/LabelSelector.md)
834. [outboundWebhookService](modules/outboundWebhookService.md)
835. [planShareService](modules/planShareService.md)
836. [planningInputService](modules/planningInputService.md)
837. [usePlanningObservation](modules/usePlanningObservation.md)
838. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
839. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
840. [calendarService](modules/calendarService.md)
841. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
842. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
843. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
844. [PersonCapacity](modules/PersonCapacity.md)
845. [PersonCapacity.test](modules/PersonCapacity.test.md)
846. [exportService](modules/exportService.md)
847. [IterationImportDialog](modules/IterationImportDialog.md)
848. [iterationService](modules/iterationService.md)
849. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
850. [planProgress.test](modules/planProgress.test.md)
851. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
852. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
853. [useWorkScope](modules/useWorkScope.md)
854. [useAnalyticsScope](modules/useAnalyticsScope.md)
855. [useWorkScope.test](modules/useWorkScope.test.md)
856. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
857. [IdentityProvider](modules/IdentityProvider.md)
858. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
859. [useLiveWindow.test](modules/useLiveWindow.test.md)
860. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
861. [planningInputService.test](modules/planningInputService.test.md)
862. [projectService](modules/projectService.md)
863. [AddMilestoneModal](modules/AddMilestoneModal.md)
864. [SetDatesPopover](modules/SetDatesPopover.md)
865. [CreateProjectModal](modules/CreateProjectModal.md)
866. [FirstRunLanding](modules/FirstRunLanding.md)
867. [useFirstRunProgress](modules/useFirstRunProgress.md)
868. [useGetStarted](modules/useGetStarted.md)
869. [useNextSetupAction](modules/useNextSetupAction.md)
870. [NextStepEmptyState](modules/NextStepEmptyState.md)
871. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
872. [releaseService](modules/releaseService.md)
873. [requestSourceService](modules/requestSourceService.md)
874. [savedViewService](modules/savedViewService.md)
875. [schedulingRulesService](modules/schedulingRulesService.md)
876. [sessionService](modules/sessionService.md)
877. [snapshotService](modules/snapshotService.md)
878. [snapshotVersions.test](modules/snapshotVersions.test.md)
879. [systemSettingsService](modules/systemSettingsService.md)
880. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
881. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
882. [taskService](modules/taskService.md)
883. [DeliveryDependencies](modules/DeliveryDependencies.md)
884. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
885. [ImportTasksModal](modules/ImportTasksModal.md)
886. [MetricCount](modules/MetricCount.md)
887. [TaskContextSummary](modules/TaskContextSummary.md)
888. [TaskDependencySelector](modules/TaskDependencySelector.md)
889. [TaskMergeDialog](modules/TaskMergeDialog.md)
890. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
891. [TaskPostponeForm](modules/TaskPostponeForm.md)
892. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
893. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
894. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
895. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
896. [useAgentRowFacts](modules/useAgentRowFacts.md)
897. [useTaskReviewer](modules/useTaskReviewer.md)
898. [TaskReviewer](modules/TaskReviewer.md)
899. [TriageActionModal](modules/TriageActionModal.md)
900. [overviewBacklog](modules/overviewBacklog.md)
901. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
902. [teamService](modules/teamService.md)
903. [TeamForm](modules/TeamForm.md)
904. [TeamForm.test](modules/TeamForm.test.md)
905. [capacityMutations](modules/capacityMutations.md)
906. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
907. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
908. [GanttBarInputs](modules/GanttBarInputs.md)
909. [AssigneePicker](modules/AssigneePicker.md)
910. [useTaskRowEdits](modules/useTaskRowEdits.md)
911. [useIterationRowData](modules/useIterationRowData.md)
912. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
913. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
914. [ImportTeamModal](modules/ImportTeamModal.md)
915. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
916. [VacationCsvImport](modules/VacationCsvImport.md)
917. [sampleProject](modules/sampleProject.md)
918. [SampleProjectAction](modules/SampleProjectAction.md)
919. [LocalProfilePicker](modules/LocalProfilePicker.md)
920. [GetStartedPanel](modules/GetStartedPanel.md)
921. [AccountMenu](modules/AccountMenu.md)
922. [UserSessionBadge](modules/UserSessionBadge.md)
923. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
924. [IdentityProvider.test](modules/IdentityProvider.test.md)
925. [assignmentOptions](modules/assignmentOptions.md)
926. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
927. [templateService](modules/templateService.md)
928. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
929. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
930. [timeEntryService](modules/timeEntryService.md)
931. [useTimeEntries](modules/useTimeEntries.md)
932. [timeEntryService.test](modules/timeEntryService.test.md)
933. [triageService](modules/triageService.md)
934. [AppSidebar](modules/AppSidebar.md)
935. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
936. [AppSidebar.test](modules/AppSidebar.test.md)
937. [QuickCapture](modules/QuickCapture.md)
938. [QuickCapture.test](modules/QuickCapture.test.md)
939. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
940. [usePlanningReadiness](modules/usePlanningReadiness.md)
941. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
942. [planningScope.test](modules/planningScope.test.md)
943. [workspaceApi](modules/workspaceApi.md)
944. [pageChrome.test](modules/pageChrome.test.md)
945. [apiError.routing.test](modules/apiError.routing.test.md)
946. [copyText](modules/copyText.md)
947. [focusLifecycle](modules/focusLifecycle.md)
948. [focusLifecycle.test](modules/focusLifecycle.test.md)
949. [formatDate](modules/formatDate.md)
950. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
951. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
952. [VacationManager](modules/VacationManager.md)
953. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
954. [IterationForm](modules/IterationForm.md)
955. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
956. [IterationForm.test](modules/IterationForm.test.md)
957. [ScopeBar](modules/ScopeBar.md)
958. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
959. [ScopeBar.test](modules/ScopeBar.test.md)
960. [NotificationsPanel](modules/NotificationsPanel.md)
961. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
962. [PlanShareSection](modules/PlanShareSection.md)
963. [PlanReviewSection](modules/PlanReviewSection.md)
964. [PlanShareSection.test](modules/PlanShareSection.test.md)
965. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
966. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
967. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
968. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
969. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
970. [TaskDiscussion](modules/TaskDiscussion.md)
971. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
972. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
973. [TaskReviewHistory](modules/TaskReviewHistory.md)
974. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
975. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
976. [TimeEntriesReport](modules/TimeEntriesReport.md)
977. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
978. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
979. [ModelCatalog](modules/ModelCatalog.md)
980. [RuntimeIdentity](modules/RuntimeIdentity.md)
981. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
982. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
983. [ConnectionSteps](modules/ConnectionSteps.md)
984. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
985. [TeamProfileManager](modules/TeamProfileManager.md)
986. [TeamDirectory](modules/TeamDirectory.md)
987. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
988. [TriageRow](modules/TriageRow.md)
989. [TriageList](modules/TriageList.md)
990. [TriageList.test](modules/TriageList.test.md)
991. [TriageSuggestions](modules/TriageSuggestions.md)
992. [planEvidence](modules/planEvidence.md)
993. [PlanSharePage](modules/PlanSharePage.md)
994. [PlanSharePage.test](modules/PlanSharePage.test.md)
995. [scopedPageRender.test](modules/scopedPageRender.test.md)
996. [graphLimitError](modules/graphLimitError.md)
997. [modelRouting](modules/modelRouting.md)
998. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
999. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
1000. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1001. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1002. [modelRouting.test](modules/modelRouting.test.md)
1003. [protectedQueries](modules/protectedQueries.md)
1004. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1005. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1006. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1007. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1008. [AgentAccessPanel](modules/AgentAccessPanel.md)
1009. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1010. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1011. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1012. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1013. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1014. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1015. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1016. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1017. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1018. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1019. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1020. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1021. [usePipeline](modules/usePipeline.md)
1022. [AgentModelAdministration](modules/AgentModelAdministration.md)
1023. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1024. [TeamPage](modules/TeamPage.md)
1025. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1026. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1027. [TeamPage.test](modules/TeamPage.test.md)
1028. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1029. [routingCheck](modules/routingCheck.md)
1030. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1031. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1032. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1033. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1034. [TaskReassign](modules/TaskReassign.md)
1035. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1036. [TaskSelectionBar](modules/TaskSelectionBar.md)
1037. [safeUrl](modules/safeUrl.md)
1038. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1039. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1040. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1041. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1042. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1043. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1044. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1045. [TriageDetailPanel](modules/TriageDetailPanel.md)
1046. [TriageConvertSource](modules/TriageConvertSource.md)
1047. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1048. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1049. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1050. [ContextHelp](modules/ContextHelp.md)
1051. [AppTopNav](modules/AppTopNav.md)
1052. [AppTopNav.test](modules/AppTopNav.test.md)
1053. [ContextHelp.test](modules/ContextHelp.test.md)
1054. [shellViewport.test](modules/shellViewport.test.md)
1055. [AccountMenu.test](modules/AccountMenu.test.md)
1056. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1057. [SettingsPage](modules/SettingsPage.md)
1058. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1059. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1060. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1061. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1062. [taskFilterDefaults](modules/taskFilterDefaults.md)
1063. [TaskFiltersBar](modules/TaskFiltersBar.md)
1064. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1065. [taskViewParams](modules/taskViewParams.md)
1066. [taskViewParams.test](modules/taskViewParams.test.md)
1067. [taskViewState](modules/taskViewState.md)
1068. [savedViewState](modules/savedViewState.md)
1069. [useSavedViewManager](modules/useSavedViewManager.md)
1070. [savedViewState.test](modules/savedViewState.test.md)
1071. [taskFilters](modules/taskFilters.md)
1072. [taskFilters.test](modules/taskFilters.test.md)
1073. [taskState](modules/taskState.md)
1074. [ReleaseForm](modules/ReleaseForm.md)
1075. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1076. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1077. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1078. [StatusChangeControl](modules/StatusChangeControl.md)
1079. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1080. [TaskWorkPanel](modules/TaskWorkPanel.md)
1081. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1082. [TaskPostponement.test](modules/TaskPostponement.test.md)
1083. [TaskReadView](modules/TaskReadView.md)
1084. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1085. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1086. [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md)
1087. [TaskReadView.test](modules/TaskReadView.test.md)
1088. [TaskReassign.test](modules/TaskReassign.test.md)
1089. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1090. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1091. [taskSearchResults](modules/taskSearchResults.md)
1092. [CommandMenu](modules/CommandMenu.md)
1093. [AppShell](modules/AppShell.md)
1094. [App](modules/App.md)
1095. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1096. [AppShell.test](modules/AppShell.test.md)
1097. [CommandMenu.test](modules/CommandMenu.test.md)
1098. [taskStateChip](modules/taskStateChip.md)
1099. [KanbanCard](modules/KanbanCard.md)
1100. [KanbanColumn](modules/KanbanColumn.md)
1101. [KanbanColumn.test](modules/KanbanColumn.test.md)
1102. [TaskRow](modules/TaskRow.md)
1103. [StoppedWork.test](modules/StoppedWork.test.md)
1104. [TaskRow.test](modules/TaskRow.test.md)
1105. [src_main](modules/src_main.md)
1106. [SettingsPage.test](modules/SettingsPage.test.md)
1107. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1108. [teamMemberLabels](modules/teamMemberLabels.md)
1109. [InitiativeForm](modules/InitiativeForm.md)
1110. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1111. [RoadmapView](modules/RoadmapView.md)
1112. [RoadmapView.test](modules/RoadmapView.test.md)
1113. [sampleProject.test](modules/sampleProject.test.md)
1114. [templateDefaults](modules/templateDefaults.md)
1115. [ProjectForm](modules/ProjectForm.md)
1116. [ProjectForm.test](modules/ProjectForm.test.md)
1117. [TaskForm](modules/TaskForm.md)
1118. [AssigneePicker.test](modules/AssigneePicker.test.md)
1119. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1120. [BacklogPanel](modules/BacklogPanel.md)
1121. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1122. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1123. [TaskEditDrawer](modules/TaskEditDrawer.md)
1124. [GanttChart](modules/GanttChart.md)
1125. [GanttChart.test](modules/GanttChart.test.md)
1126. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1127. [ProjectTaskTree](modules/ProjectTaskTree.md)
1128. [ProjectTasksTab](modules/ProjectTasksTab.md)
1129. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1130. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1131. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1132. [TaskForm.test](modules/TaskForm.test.md)
1133. [TaskFormSections.test](modules/TaskFormSections.test.md)
1134. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1135. [GanttPage](modules/GanttPage.md)
1136. [GanttPage.test](modules/GanttPage.test.md)
1137. [MyWorkPage](modules/MyWorkPage.md)
1138. [MyWorkPage.test](modules/MyWorkPage.test.md)
1139. [TriagePage](modules/TriagePage.md)
1140. [TriagePage.test](modules/TriagePage.test.md)
1141. [ganttChrome.test](modules/ganttChrome.test.md)
1142. [visibleWork](modules/visibleWork.md)
1143. [KanbanBoard](modules/KanbanBoard.md)
1144. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1145. [KanbanBoard.test](modules/KanbanBoard.test.md)
1146. [TaskList](modules/TaskList.md)
1147. [TaskList.test](modules/TaskList.test.md)
1148. [overviewSignals](modules/overviewSignals.md)
1149. [PipelineView](modules/PipelineView.md)
1150. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1151. [overviewSignals.test](modules/overviewSignals.test.md)
1152. [TasksPage](modules/TasksPage.md)
1153. [backlogScope.test](modules/backlogScope.test.md)
1154. [TasksPage.board.test](modules/TasksPage.board.test.md)
1155. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1156. [TasksPage.test](modules/TasksPage.test.md)
1157. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1158. [visibleWork.test](modules/visibleWork.test.md)
1159. [workNumbers](modules/workNumbers.md)
1160. [OnTrackSummary](modules/OnTrackSummary.md)
1161. [StatusDistribution](modules/StatusDistribution.md)
1162. [IterationOutlook.test](modules/IterationOutlook.test.md)
1163. [CapacityTable](modules/CapacityTable.md)
1164. [TeamList](modules/TeamList.md)
1165. [CapacitySection](modules/CapacitySection.md)
1166. [CapacitySection.test](modules/CapacitySection.test.md)
1167. [IterationCapacityLine](modules/IterationCapacityLine.md)
1168. [TeamList.test](modules/TeamList.test.md)
1169. [IterationList](modules/IterationList.md)
1170. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1171. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1172. [PlanBlockersSection](modules/PlanBlockersSection.md)
1173. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1174. [PlanScheduleSection](modules/PlanScheduleSection.md)
1175. [PlanWorkSection](modules/PlanWorkSection.md)
1176. [projectDetailShared](modules/projectDetailShared.md)
1177. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1178. [MilestonesSection](modules/MilestonesSection.md)
1179. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1180. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1181. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1182. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1183. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1184. [WorkMetricsLine](modules/WorkMetricsLine.md)
1185. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1186. [MetricCount.test](modules/MetricCount.test.md)
1187. [planningLinks.test](modules/planningLinks.test.md)
1188. [AnalyticsPage](modules/AnalyticsPage.md)
1189. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1190. [scopedPages.test](modules/scopedPages.test.md)
1191. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1192. [OverviewPage](modules/OverviewPage.md)
1193. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1194. [OverviewPage.test](modules/OverviewPage.test.md)
1195. [PlanPage](modules/PlanPage.md)
1196. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1197. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1198. [PlanIterations.test](modules/PlanIterations.test.md)
1199. [PlanPage.test](modules/PlanPage.test.md)
1200. [ProjectDetailPage](modules/ProjectDetailPage.md)
1201. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1202. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1203. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1204. [ProjectsPage](modules/ProjectsPage.md)
1205. [ProjectsPage.test](modules/ProjectsPage.test.md)
1206. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1207. [vite.config](modules/vite.config.md)
1208. [vitest.config](modules/vitest.config.md)
1209. [create_agent_actor](modules/create_agent_actor.md)
1210. [generate_workchord_keys](modules/generate_workchord_keys.md)
1211. [setup_agent_team](modules/setup_agent_team.md)
1212. [build_agent_skills](modules/build_agent_skills.md)
1213. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1214. [android_qualification](modules/android_qualification.md)
1215. [android_web_peer](modules/android_web_peer.md)
1216. [apt_runtime](modules/apt_runtime.md)
1217. [browser_performance](modules/browser_performance.md)
1218. [browser_planning_inputs](modules/browser_planning_inputs.md)
1219. [browser_worker](modules/browser_worker.md)
1220. [browser_managed_work](modules/browser_managed_work.md)
1221. [browser_write_readback](modules/browser_write_readback.md)
1222. [check_markdown_links](modules/check_markdown_links.md)
1223. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1224. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1225. [ci_runtime](modules/ci_runtime.md)
1226. [classify_change_scope](modules/classify_change_scope.md)
1227. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1228. [postgres_runtime](modules/postgres_runtime.md)
1229. [qualify_iteration_job](modules/qualify_iteration_job.md)
1230. [run_android_checks](modules/run_android_checks.md)
1231. [run_disposable_checks](modules/run_disposable_checks.md)
1232. [select_backend_tests](modules/select_backend_tests.md)
1233. [serve_disposable_api](modules/serve_disposable_api.md)
1234. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1235. [test_apt_runtime](modules/test_apt_runtime.md)
1236. [test_check_markdown_links](modules/test_check_markdown_links.md)
1237. [test_ci_runtime](modules/test_ci_runtime.md)
1238. [test_classify_change_scope](modules/test_classify_change_scope.md)
1239. [test_database_shards](modules/test_database_shards.md)
1240. [test_native_runtimes](modules/test_native_runtimes.md)
1241. [test_select_backend_tests](modules/test_select_backend_tests.md)
1242. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1243. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1244. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1245. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1246. [generate_client_contract](modules/generate_client_contract.md)
1247. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1248. [load_common](modules/load_common.md)
1249. [collect](modules/collect.md)
1250. [result](modules/result.md)
1251. [compare](modules/compare.md)
1252. [finalize](modules/finalize.md)
1253. [qualify](modules/qualify.md)
1254. [resilience](modules/resilience.md)
1255. [run](modules/run.md)
1256. [seal](modules/seal.md)
1257. [seed](modules/seed.md)
1258. [source_binding](modules/source_binding.md)
1259. [local_baseline](modules/local_baseline.md)
1260. [service_worksets](modules/service_worksets.md)
1261. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1262. [isolated_rehearsal](modules/isolated_rehearsal.md)
1263. [seed_adoption_env](modules/seed_adoption_env.md)
1264. [write_deployment_record](modules/write_deployment_record.md)

## Module-level side effects

| Module | Import-time calls |
|--------|-------------------|
| [acceptance_artifacts](modules/acceptance_artifacts.md) | `RECEIPT_NAME = re.compile`, `PUBLIC_PIN_NAME = re.compile` |
| [build_identity](modules/build_identity.md) | `BUILD_IDENTITY_PATH = Path` |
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
| [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md) | `githubServiceMock = hoisted`, `mock`, `describe` |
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
| [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskReadView.test](modules/TaskReadView.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReassign.test](modules/TaskReassign.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe` |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | `service = hoisted`, `mock`, `mock`, `describe`, `describe` |
| [TaskReviewHistory.test](modules/TaskReviewHistory.test.md) | `mock`, `it` |
| [TaskRow.test](modules/TaskRow.test.md) | `describe` |
| [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md) | `service = hoisted`, `iterations = hoisted`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | `taskServiceMock = hoisted`, `mock`, `mock`, `describe` |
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
