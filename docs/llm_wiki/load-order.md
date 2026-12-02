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
76. [query_limits](modules/query_limits.md)
77. [refusal_next_steps](modules/refusal_next_steps.md)
78. [runtime_telemetry](modules/runtime_telemetry.md)
79. [database_runtime](modules/database_runtime.md)
80. [app_maintenance](modules/app_maintenance.md)
81. [mutation_versions](modules/mutation_versions.md)
82. [schemas_agent_connect](modules/schemas_agent_connect.md)
83. [schemas_agent_planning](modules/schemas_agent_planning.md)
84. [agent_skill_bundle](modules/agent_skill_bundle.md)
85. [agent_team_setup](modules/agent_team_setup.md)
86. [schemas_autonomy](modules/schemas_autonomy.md)
87. [schemas_common](modules/schemas_common.md)
88. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
89. [delivery_metrics](modules/delivery_metrics.md)
90. [schemas_execution_usage](modules/schemas_execution_usage.md)
91. [import_review](modules/import_review.md)
92. [schemas_intake](modules/schemas_intake.md)
93. [schemas_label](modules/schemas_label.md)
94. [schemas_maintenance](modules/schemas_maintenance.md)
95. [manual_provenance](modules/manual_provenance.md)
96. [schemas_plan_share](modules/schemas_plan_share.md)
97. [planning_inputs](modules/planning_inputs.md)
98. [schemas_calendar](modules/schemas_calendar.md)
99. [schemas_review_evidence](modules/schemas_review_evidence.md)
100. [schemas_saved_view](modules/schemas_saved_view.md)
101. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
102. [schemas_session](modules/schemas_session.md)
103. [snapshot](modules/snapshot.md)
104. [schemas_system_settings](modules/schemas_system_settings.md)
105. [schemas_email_settings](modules/schemas_email_settings.md)
106. [schemas_task_domain](modules/schemas_task_domain.md)
107. [schemas_task_replacement](modules/schemas_task_replacement.md)
108. [task_routing](modules/task_routing.md)
109. [schemas_task_brief](modules/schemas_task_brief.md)
110. [schemas_llm](modules/schemas_llm.md)
111. [schemas_team](modules/schemas_team.md)
112. [schemas_template](modules/schemas_template.md)
113. [schemas_time_entry](modules/schemas_time_entry.md)
114. [time_report](modules/time_report.md)
115. [schemas_work_metrics](modules/schemas_work_metrics.md)
116. [schemas_iteration](modules/schemas_iteration.md)
117. [schemas_project](modules/schemas_project.md)
118. [schemas_release](modules/schemas_release.md)
119. [security](modules/security.md)
120. [server_features](modules/server_features.md)
121. [agent_routing_policy](modules/agent_routing_policy.md)
122. [agent_routing](modules/agent_routing.md)
123. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
124. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
125. [agent_routing_rollout](modules/agent_routing_rollout.md)
126. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
127. [routers_agent_connect](modules/routers_agent_connect.md)
128. [agent_team_credentials](modules/agent_team_credentials.md)
129. [bounded_scope_reads](modules/bounded_scope_reads.md)
130. [import_review_service](modules/import_review_service.md)
131. [language_service](modules/language_service.md)
132. [plan_checkpoints](modules/plan_checkpoints.md)
133. [planning_input_context](modules/planning_input_context.md)
134. [planning_issues](modules/planning_issues.md)
135. [scheduling_rules_service](modules/scheduling_rules_service.md)
136. [upgrade_service](modules/upgrade_service.md)
137. [upgrade](modules/upgrade.md)
138. [settings_read](modules/settings_read.md)
139. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
140. [sql_semantics](modules/sql_semantics.md)
141. [exceptions](modules/exceptions.md)
142. [github_links](modules/github_links.md)
143. [schemas_github](modules/schemas_github.md)
144. [text_similarity](modules/text_similarity.md)
145. [time](modules/time.md)
146. [observability](modules/observability.md)
147. [app_database](modules/app_database.md)
148. [models_autonomy](modules/models_autonomy.md)
149. [models_calendar](modules/models_calendar.md)
150. [models_capacity](modules/models_capacity.md)
151. [models_database_migration](modules/models_database_migration.md)
152. [models_delivery_dependency](modules/models_delivery_dependency.md)
153. [models_discussion](modules/models_discussion.md)
154. [models_execution_usage](modules/models_execution_usage.md)
155. [models_external_link](modules/models_external_link.md)
156. [models_github](modules/models_github.md)
157. [models_identity](modules/models_identity.md)
158. [models_iteration](modules/models_iteration.md)
159. [models_label](modules/models_label.md)
160. [models_maintenance](modules/models_maintenance.md)
161. [native_connection](modules/native_connection.md)
162. [models_outbound_webhook](modules/models_outbound_webhook.md)
163. [models_plan_share](modules/models_plan_share.md)
164. [models_release](modules/models_release.md)
165. [models_project](modules/models_project.md)
166. [models_request_source](modules/models_request_source.md)
167. [models_routing_calibration](modules/models_routing_calibration.md)
168. [models_routing_qualification](modules/models_routing_qualification.md)
169. [models_runtime_observation](modules/models_runtime_observation.md)
170. [models_saved_view](modules/models_saved_view.md)
171. [models_system_settings](modules/models_system_settings.md)
172. [models_task](modules/models_task.md)
173. [recovery](modules/recovery.md)
174. [models_task_brief](modules/models_task_brief.md)
175. [models_task_postponement](modules/models_task_postponement.md)
176. [models_task_replacement](modules/models_task_replacement.md)
177. [task_status_log](modules/task_status_log.md)
178. [team_member](modules/team_member.md)
179. [models_agent](modules/models_agent.md)
180. [delivery_observation](modules/delivery_observation.md)
181. [models_template](modules/models_template.md)
182. [models_time_entry](modules/models_time_entry.md)
183. [models_triage](modules/models_triage.md)
184. [user_session](modules/user_session.md)
185. [models___init__](modules/models___init__.md)
186. [catalog](modules/catalog.md)
187. [database_migration_canonical](modules/database_migration_canonical.md)
188. [source](modules/source.md)
189. [transfer](modules/transfer.md)
190. [cli_database_migration](modules/cli_database_migration.md)
191. [database_migration___init__](modules/database_migration___init__.md)
192. [migrations_env](modules/migrations_env.md)
193. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
194. [calendar_rules](modules/calendar_rules.md)
195. [calendar_service](modules/calendar_service.md)
196. [calendars](modules/calendars.md)
197. [capacity_adjustments](modules/capacity_adjustments.md)
198. [capacity_service](modules/capacity_service.md)
199. [routers_capacity](modules/routers_capacity.md)
200. [delivery_dependency_service](modules/delivery_dependency_service.md)
201. [delivery_metrics_service](modules/delivery_metrics_service.md)
202. [dependency_order](modules/dependency_order.md)
203. [discussion_service](modules/discussion_service.md)
204. [execution_planning_window](modules/execution_planning_window.md)
205. [allocation_removal](modules/allocation_removal.md)
206. [identity_service](modules/identity_service.md)
207. [import_planning_service](modules/import_planning_service.md)
208. [iteration_date_move](modules/iteration_date_move.md)
209. [iteration_service](modules/iteration_service.md)
210. [iterations](modules/iterations.md)
211. [label_service](modules/label_service.md)
212. [labels](modules/labels.md)
213. [manual_provenance_service](modules/manual_provenance_service.md)
214. [native_session_service](modules/native_session_service.md)
215. [saved_view_service](modules/saved_view_service.md)
216. [session_service](modules/session_service.md)
217. [http_authority](modules/http_authority.md)
218. [routers_identity](modules/routers_identity.md)
219. [saved_views](modules/saved_views.md)
220. [routers_session](modules/routers_session.md)
221. [task_brief_service](modules/task_brief_service.md)
222. [task_context_revision_service](modules/task_context_revision_service.md)
223. [task_display_state](modules/task_display_state.md)
224. [task_domain_service](modules/task_domain_service.md)
225. [task_hierarchy_service](modules/task_hierarchy_service.md)
226. [task_postponement_service](modules/task_postponement_service.md)
227. [task_reactivation_service](modules/task_reactivation_service.md)
228. [task_recovery_service](modules/task_recovery_service.md)
229. [task_replacement_service](modules/task_replacement_service.md)
230. [task_routing_service](modules/task_routing_service.md)
231. [task_timeline_service](modules/task_timeline_service.md)
232. [team_service](modules/team_service.md)
233. [routers_team](modules/routers_team.md)
234. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
235. [snapshot_service](modules/snapshot_service.md)
236. [plan_share_service](modules/plan_share_service.md)
237. [plan_shares](modules/plan_shares.md)
238. [template_service](modules/template_service.md)
239. [templates](modules/templates.md)
240. [time_entry_service](modules/time_entry_service.md)
241. [time_report_service](modules/time_report_service.md)
242. [services_work_metrics](modules/services_work_metrics.md)
243. [capacity_transfers](modules/capacity_transfers.md)
244. [import_parser](modules/import_parser.md)
245. [url_policy](modules/url_policy.md)
246. [schemas_external_link](modules/schemas_external_link.md)
247. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
248. [schemas_request_source](modules/schemas_request_source.md)
249. [review_provenance](modules/review_provenance.md)
250. [system_settings_service](modules/system_settings_service.md)
251. [routers_system_settings](modules/routers_system_settings.md)
252. [email_settings_service](modules/email_settings_service.md)
253. [routers_email_settings](modules/routers_email_settings.md)
254. [notification_service](modules/notification_service.md)
255. [outbound_webhook_service](modules/outbound_webhook_service.md)
256. [worker](modules/worker.md)
257. [outbound_webhooks](modules/outbound_webhooks.md)
258. [external_link_service](modules/external_link_service.md)
259. [github_status_service](modules/github_status_service.md)
260. [github_reconciliation_service](modules/github_reconciliation_service.md)
261. [request_source_service](modules/request_source_service.md)
262. [request_sources](modules/request_sources.md)
263. [project_service](modules/project_service.md)
264. [task_status_service](modules/task_status_service.md)
265. [source_link_policy](modules/source_link_policy.md)
266. [schemas_task](modules/schemas_task.md)
267. [schemas_gantt](modules/schemas_gantt.md)
268. [schemas_task_postponement](modules/schemas_task_postponement.md)
269. [task_detail](modules/task_detail.md)
270. [schemas_triage](modules/schemas_triage.md)
271. [schemas___init__](modules/schemas___init__.md)
272. [schemas_agent](modules/schemas_agent.md)
273. [agent_run_read](modules/agent_run_read.md)
274. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
275. [agent_readiness](modules/agent_readiness.md)
276. [llm_service](modules/llm_service.md)
277. [runtime_observation_service](modules/runtime_observation_service.md)
278. [task_detail_service](modules/task_detail_service.md)
279. [task_import_service](modules/task_import_service.md)
280. [task_service](modules/task_service.md)
281. [export](modules/export.md)
282. [snapshots](modules/snapshots.md)
283. [agent_routing_observability](modules/agent_routing_observability.md)
284. [agent_service](modules/agent_service.md)
285. [iteration_publish](modules/iteration_publish.md)
286. [iteration_dispatch](modules/iteration_dispatch.md)
287. [iteration_supervisor](modules/iteration_supervisor.md)
288. [agent_skill_bundles](modules/agent_skill_bundles.md)
289. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
290. [agent_routing_service](modules/agent_routing_service.md)
291. [agent_team_setup_service](modules/agent_team_setup_service.md)
292. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
293. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
294. [execution_reconciliation](modules/execution_reconciliation.md)
295. [execution_usage_service](modules/execution_usage_service.md)
296. [routers_task_domain](modules/routers_task_domain.md)
297. [delivery_dependencies](modules/delivery_dependencies.md)
298. [routers_discussion](modules/routers_discussion.md)
299. [time_entries](modules/time_entries.md)
300. [agent_run_read_service](modules/agent_run_read_service.md)
301. [github_status_automation_service](modules/github_status_automation_service.md)
302. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
303. [maintenance_window_service](modules/maintenance_window_service.md)
304. [maintenance_windows](modules/maintenance_windows.md)
305. [release_service](modules/release_service.md)
306. [projects](modules/projects.md)
307. [services_review_evidence](modules/services_review_evidence.md)
308. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
309. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
310. [scheduler_service](modules/scheduler_service.md)
311. [routers_gantt](modules/routers_gantt.md)
312. [routers_llm](modules/routers_llm.md)
313. [agent_planning_service](modules/agent_planning_service.md)
314. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
315. [retained_planning_output](modules/retained_planning_output.md)
316. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
317. [tasks](modules/tasks.md)
318. [triage_service](modules/triage_service.md)
319. [routers_triage](modules/routers_triage.md)
320. [agent_work_service](modules/agent_work_service.md)
321. [mcp_agent_tools](modules/mcp_agent_tools.md)
322. [mcp_server](modules/mcp_server.md)
323. [routers_agent](modules/routers_agent.md)
324. [routers_agent_planning](modules/routers_agent_planning.md)
325. [agent_catalog](modules/agent_catalog.md)
326. [github_webhook_service](modules/github_webhook_service.md)
327. [routers_github](modules/routers_github.md)
328. [web_intake_service](modules/web_intake_service.md)
329. [routers_intake](modules/routers_intake.md)
330. [app_main](modules/app_main.md)
331. [routers___init__](modules/routers___init__.md)
332. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
333. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
334. [test_server_acceptance](modules/test_server_acceptance.md)
335. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
336. [test_work_package_service](modules/test_work_package_service.md)
337. [test_database_configuration](modules/test_database_configuration.md)
338. [test_deployment_topology](modules/test_deployment_topology.md)
339. [test_observability](modules/test_observability.md)
340. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
341. [test_query_boundaries](modules/test_query_boundaries.md)
342. [test_runtime_policy](modules/test_runtime_policy.md)
343. [test_schema_behavior](modules/test_schema_behavior.md)
344. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
345. [test_cutover_evidence](modules/test_cutover_evidence.md)
346. [test_documentation_boundary](modules/test_documentation_boundary.md)
347. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
348. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
349. [test_source_preflight](modules/test_source_preflight.md)
350. [test_transfer_catalog](modules/test_transfer_catalog.md)
351. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
352. [0001_wave0_probe](modules/0001_wave0_probe.md)
353. [test_allocation_identity](modules/test_allocation_identity.md)
354. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
355. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
356. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
357. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
358. [test_initial_schema](modules/test_initial_schema.md)
359. [test_profile_identity](modules/test_profile_identity.md)
360. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
361. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
362. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
363. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
364. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
365. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
366. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
367. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
368. [test_android_cleanup](modules/test_android_cleanup.md)
369. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
370. [test_load_tooling](modules/test_load_tooling.md)
371. [test_local_baseline](modules/test_local_baseline.md)
372. [test_routing_evidence](modules/test_routing_evidence.md)
373. [support_database](modules/support_database.md)
374. [database_shards](modules/database_shards.md)
375. [delivery](modules/delivery.md)
376. [factories](modules/factories.md)
377. [faults](modules/faults.md)
378. [iteration_cli_child](modules/iteration_cli_child.md)
379. [runtime_peer](modules/runtime_peer.md)
380. [schema](modules/schema.md)
381. [support___init__](modules/support___init__.md)
382. [conftest](modules/conftest.md)
383. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
384. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
385. [test_project_identity](modules/test_project_identity.md)
386. [test_project_identity_scope](modules/test_project_identity_scope.md)
387. [test_populated_history_migration](modules/test_populated_history_migration.md)
388. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
389. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
390. [transactions](modules/transactions.md)
391. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
392. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
393. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
394. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
395. [test_agent_routing_data](modules/test_agent_routing_data.md)
396. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
397. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
398. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
399. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
400. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
401. [test_agent_routing_service](modules/test_agent_routing_service.md)
402. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
403. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
404. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
405. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
406. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
407. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
408. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
409. [test_authority_migrations](modules/test_authority_migrations.md)
410. [test_capacity_contract](modules/test_capacity_contract.md)
411. [test_client_contract](modules/test_client_contract.md)
412. [test_database_harness](modules/test_database_harness.md)
413. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
414. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
415. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
416. [test_agent_team_setup](modules/test_agent_team_setup.md)
417. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
418. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
419. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
420. [test_analytics_scopes](modules/test_analytics_scopes.md)
421. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
422. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
423. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
424. [test_deployment_configuration](modules/test_deployment_configuration.md)
425. [test_deployment_record](modules/test_deployment_record.md)
426. [test_effective_deferral](modules/test_effective_deferral.md)
427. [test_execution_usage](modules/test_execution_usage.md)
428. [test_execution_working_dates](modules/test_execution_working_dates.md)
429. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
430. [test_github_reconciliation](modules/test_github_reconciliation.md)
431. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
432. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
433. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
434. [test_intake_source_link](modules/test_intake_source_link.md)
435. [test_iteration_hooks](modules/test_iteration_hooks.md)
436. [test_iteration_profiles](modules/test_iteration_profiles.md)
437. [test_iteration_publish](modules/test_iteration_publish.md)
438. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
439. [test_iteration_watch](modules/test_iteration_watch.md)
440. [test_managed_authority](modules/test_managed_authority.md)
441. [test_allocation_recovery](modules/test_allocation_recovery.md)
442. [test_assignment_paging](modules/test_assignment_paging.md)
443. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
444. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
445. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
446. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
447. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
448. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
449. [test_metric_matches](modules/test_metric_matches.md)
450. [test_mobile_contract](modules/test_mobile_contract.md)
451. [test_mutation_versions](modules/test_mutation_versions.md)
452. [test_native_connections](modules/test_native_connections.md)
453. [test_observer_sessions](modules/test_observer_sessions.md)
454. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
455. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
456. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
457. [test_person_run_reads](modules/test_person_run_reads.md)
458. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
459. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
460. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
461. [test_plan_shares](modules/test_plan_shares.md)
462. [test_planning_input_context](modules/test_planning_input_context.md)
463. [test_planning_issues](modules/test_planning_issues.md)
464. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
465. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
466. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
467. [test_process_roles](modules/test_process_roles.md)
468. [test_profile_capacity](modules/test_profile_capacity.md)
469. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
470. [test_planning_read_models](modules/test_planning_read_models.md)
471. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
472. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
473. [test_project_review_policy](modules/test_project_review_policy.md)
474. [test_project_working_timezone](modules/test_project_working_timezone.md)
475. [test_readiness_detail](modules/test_readiness_detail.md)
476. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
477. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
478. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
479. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
480. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
481. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
482. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
483. [test_runtime_observations](modules/test_runtime_observations.md)
484. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
485. [test_saved_view_service](modules/test_saved_view_service.md)
486. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
487. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
488. [test_maintenance_window](modules/test_maintenance_window.md)
489. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
490. [test_schedule_working_date](modules/test_schedule_working_date.md)
491. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
492. [test_server_features](modules/test_server_features.md)
493. [test_settings_read_access](modules/test_settings_read_access.md)
494. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
495. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
496. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
497. [test_task_domain](modules/test_task_domain.md)
498. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
499. [test_delivery_metrics](modules/test_delivery_metrics.md)
500. [test_human_work_queries](modules/test_human_work_queries.md)
501. [test_task_discussion](modules/test_task_discussion.md)
502. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
503. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
504. [test_task_pagination](modules/test_task_pagination.md)
505. [test_task_postponement](modules/test_task_postponement.md)
506. [test_task_reactivation](modules/test_task_reactivation.md)
507. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
508. [test_task_supersession](modules/test_task_supersession.md)
509. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
510. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
511. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
512. [test_review_provenance](modules/test_review_provenance.md)
513. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
514. [test_capacity_transfers](modules/test_capacity_transfers.md)
515. [test_iteration_date_move](modules/test_iteration_date_move.md)
516. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
517. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
518. [test_routing_preview_size](modules/test_routing_preview_size.md)
519. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
520. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
521. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
522. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
523. [test_execution_planning_window](modules/test_execution_planning_window.md)
524. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
525. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
526. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
527. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
528. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
529. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
530. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
531. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
532. [test_task_replacement](modules/test_task_replacement.md)
533. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
534. [test_team_topology_read](modules/test_team_topology_read.md)
535. [test_terminal_task_states](modules/test_terminal_task_states.md)
536. [test_time_entries](modules/test_time_entries.md)
537. [test_time_reports](modules/test_time_reports.md)
538. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
539. [test_unused_allocation](modules/test_unused_allocation.md)
540. [test_verification_preview_history](modules/test_verification_preview_history.md)
541. [test_verifier_presence](modules/test_verifier_presence.md)
542. [test_work_correctness](modules/test_work_correctness.md)
543. [test_work_delivery_links](modules/test_work_delivery_links.md)
544. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
545. [single-page-toolbar](modules/single-page-toolbar.md)
546. [eslint.config](modules/eslint.config.md)
547. [check-bundle-budget](modules/check-bundle-budget.md)
548. [check-query-feedback](modules/check-query-feedback.md)
549. [check-tailwind-classes](modules/check-tailwind-classes.md)
550. [check-task-selection-layout](modules/check-task-selection-layout.md)
551. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
552. [find-unused-exports](modules/find-unused-exports.md)
553. [Checkbox](modules/Checkbox.md)
554. [CollapsibleSection](modules/CollapsibleSection.md)
555. [DisabledReason](modules/DisabledReason.md)
556. [Input](modules/Input.md)
557. [Input.test](modules/Input.test.md)
558. [Select](modules/Select.md)
559. [Textarea](modules/Textarea.md)
560. [buttonStyles](modules/buttonStyles.md)
561. [Button](modules/Button.md)
562. [Button.test](modules/Button.test.md)
563. [ButtonLink](modules/ButtonLink.md)
564. [ButtonLink.test](modules/ButtonLink.test.md)
565. [dialogLayer](modules/dialogLayer.md)
566. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
567. [Modal](modules/Modal.md)
568. [ConfirmDialog](modules/ConfirmDialog.md)
569. [formControlLabels.test](modules/formControlLabels.test.md)
570. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
571. [leaveGuardBypass](modules/leaveGuardBypass.md)
572. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
573. [useConfirmDialog](modules/useConfirmDialog.md)
574. [LiveWindowStatus](modules/LiveWindowStatus.md)
575. [WorkFreshness](modules/WorkFreshness.md)
576. [toast](modules/toast.md)
577. [ToastProvider](modules/ToastProvider.md)
578. [ToastProvider.test](modules/ToastProvider.test.md)
579. [unscheduledReason](modules/unscheduledReason.md)
580. [UnscheduledTasks](modules/UnscheduledTasks.md)
581. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
582. [LabelChip](modules/LabelChip.md)
583. [BrandMark](modules/BrandMark.md)
584. [ScopePicker](modules/ScopePicker.md)
585. [commandMenuEvents](modules/commandMenuEvents.md)
586. [setupGuideEvents](modules/setupGuideEvents.md)
587. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
588. [projectPortfolio](modules/projectPortfolio.md)
589. [AccessKeysSummary](modules/AccessKeysSummary.md)
590. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
591. [ConstraintsPanel](modules/ConstraintsPanel.md)
592. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
593. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
594. [WithheldValuesNote](modules/WithheldValuesNote.md)
595. [protectedQueryKeys](modules/protectedQueryKeys.md)
596. [settingsFieldLabels](modules/settingsFieldLabels.md)
597. [sharedUnlock](modules/sharedUnlock.md)
598. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
599. [AssigneeSelect](modules/AssigneeSelect.md)
600. [claimTime](modules/claimTime.md)
601. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
602. [SortableTaskItem](modules/SortableTaskItem.md)
603. [TaskCreateSections](modules/TaskCreateSections.md)
604. [TaskViewOptions](modules/TaskViewOptions.md)
605. [taskDraftStorage](modules/taskDraftStorage.md)
606. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
607. [taskRowValues](modules/taskRowValues.md)
608. [taskViewSession](modules/taskViewSession.md)
609. [useDraftDismissal](modules/useDraftDismissal.md)
610. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
611. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
612. [useTaskSelection](modules/useTaskSelection.md)
613. [ModelBindings](modules/ModelBindings.md)
614. [directoryModel](modules/directoryModel.md)
615. [directoryModel.test](modules/directoryModel.test.md)
616. [FilterBar](modules/FilterBar.md)
617. [InlineEmptyState](modules/InlineEmptyState.md)
618. [MasterProgress](modules/MasterProgress.md)
619. [MasterProgress.test](modules/MasterProgress.test.md)
620. [OverflowMenu](modules/OverflowMenu.md)
621. [PageLayout](modules/PageLayout.md)
622. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
623. [PageToolbar](modules/PageToolbar.md)
624. [PageToolbar.test](modules/PageToolbar.test.md)
625. [SectionCard](modules/SectionCard.md)
626. [SegmentedControl](modules/SegmentedControl.md)
627. [Select.test](modules/Select.test.md)
628. [SlideOverDrawer](modules/SlideOverDrawer.md)
629. [StickyRail](modules/StickyRail.md)
630. [ViewSwitch](modules/ViewSwitch.md)
631. [index](modules/index.md)
632. [tone](modules/tone.md)
633. [projectStatusStyles](modules/projectStatusStyles.md)
634. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
635. [Pill](modules/Pill.md)
636. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
637. [tone.test](modules/tone.test.md)
638. [agentDispatch](modules/agentDispatch.md)
639. [taskRowParts](modules/taskRowParts.md)
640. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
641. [connectAgent](modules/connectAgent.md)
642. [manifestLocations](modules/manifestLocations.md)
643. [manifestLocations.test](modules/manifestLocations.test.md)
644. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
645. [AgentTeamStepList](modules/AgentTeamStepList.md)
646. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
647. [statusScopes](modules/statusScopes.md)
648. [statusScopes.test](modules/statusScopes.test.md)
649. [firstRunSteps](modules/firstRunSteps.md)
650. [getStartedVisibility](modules/getStartedVisibility.md)
651. [sampleProject.fixture](modules/sampleProject.fixture.md)
652. [sampleProjectStore](modules/sampleProjectStore.md)
653. [setupReturn](modules/setupReturn.md)
654. [accountMenuRow](modules/accountMenuRow.md)
655. [credentialRemount](modules/credentialRemount.md)
656. [identityContext](modules/identityContext.md)
657. [useProjectEditAccess](modules/useProjectEditAccess.md)
658. [mutationFeedback](modules/mutationFeedback.md)
659. [overviewTaskThread](modules/overviewTaskThread.md)
660. [planningMasters_masters](modules/planningMasters_masters.md)
661. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
662. [planningReturn](modules/planningReturn.md)
663. [planCheckpoints](modules/planCheckpoints.md)
664. [planCheckpoints.test](modules/planCheckpoints.test.md)
665. [planningTaskIssues](modules/planningTaskIssues.md)
666. [atRiskReasons](modules/atRiskReasons.md)
667. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
668. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
669. [scheduleEvidence](modules/scheduleEvidence.md)
670. [useIterationPanels](modules/useIterationPanels.md)
671. [scopeStore](modules/scopeStore.md)
672. [taskTransitions](modules/taskTransitions.md)
673. [taskTransitions.test](modules/taskTransitions.test.md)
674. [useLiveWindow](modules/useLiveWindow.md)
675. [workQueryFreshness](modules/workQueryFreshness.md)
676. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
677. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
678. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
679. [emptyStates](modules/emptyStates.md)
680. [emptyStates.test](modules/emptyStates.test.md)
681. [firstRun](modules/firstRun.md)
682. [landing.en](modules/landing.en.md)
683. [landing.ru](modules/landing.ru.md)
684. [literals.ru](modules/literals.ru.md)
685. [pagination](modules/pagination.md)
686. [plan.ru](modules/plan.ru.md)
687. [planSchedule](modules/planSchedule.md)
688. [planWork](modules/planWork.md)
689. [planningInputMessages](modules/planningInputMessages.md)
690. [surfaces.ru](modules/surfaces.ru.md)
691. [teamwork.en](modules/teamwork.en.md)
692. [teamwork.ru](modules/teamwork.ru.md)
693. [timeEntries](modules/timeEntries.md)
694. [resources.en](modules/resources.en.md)
695. [agentDispatch.test](modules/agentDispatch.test.md)
696. [englishNames.test](modules/englishNames.test.md)
697. [i18n](modules/i18n.md)
698. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
699. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
700. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
701. [triageUtils](modules/triageUtils.md)
702. [StatusPill](modules/StatusPill.md)
703. [TriageToolbar](modules/TriageToolbar.md)
704. [dateLocale](modules/dateLocale.md)
705. [InteractiveCalendar](modules/InteractiveCalendar.md)
706. [formatsAndWording.test](modules/formatsAndWording.test.md)
707. [planWork.test](modules/planWork.test.md)
708. [resources.ru](modules/resources.ru.md)
709. [i18n.test](modules/i18n.test.md)
710. [russianNames.test](modules/russianNames.test.md)
711. [schedulingDisplay](modules/schedulingDisplay.md)
712. [seedDisplay](modules/seedDisplay.md)
713. [SavedViewsControl](modules/SavedViewsControl.md)
714. [seedDisplay.test](modules/seedDisplay.test.md)
715. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
716. [destinations](modules/destinations.md)
717. [legacyPaths](modules/legacyPaths.md)
718. [LegacyRedirect](modules/LegacyRedirect.md)
719. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
720. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
721. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
722. [routeModules](modules/routeModules.md)
723. [DocumentMetadata](modules/DocumentMetadata.md)
724. [destinations.test](modules/destinations.test.md)
725. [helpContexts](modules/helpContexts.md)
726. [helpContexts.test](modules/helpContexts.test.md)
727. [scopeParams](modules/scopeParams.md)
728. [namedIteration](modules/namedIteration.md)
729. [namedIteration.test](modules/namedIteration.test.md)
730. [workScope](modules/workScope.md)
731. [useScopeLink](modules/useScopeLink.md)
732. [Breadcrumbs](modules/Breadcrumbs.md)
733. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
734. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
735. [PlanReturnBar](modules/PlanReturnBar.md)
736. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
737. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
738. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
739. [SetupReturnBar](modules/SetupReturnBar.md)
740. [useScopeLink.test](modules/useScopeLink.test.md)
741. [workScope.test](modules/workScope.test.md)
742. [scopeParams.check.test](modules/scopeParams.check.test.md)
743. [workspaces](modules/workspaces.md)
744. [workspaces.test](modules/workspaces.test.md)
745. [LandingPage](modules/LandingPage.md)
746. [NotFoundPage](modules/NotFoundPage.md)
747. [healthService](modules/healthService.md)
748. [SystemHealthPanel](modules/SystemHealthPanel.md)
749. [iterationStore](modules/iterationStore.md)
750. [iterationStore.test](modules/iterationStore.test.md)
751. [themeStore](modules/themeStore.md)
752. [BareLayout](modules/BareLayout.md)
753. [colorRoles.test](modules/colorRoles.test.md)
754. [planning-masters.test](modules/planning-masters.test.md)
755. [accessibilityInvariants](modules/accessibilityInvariants.md)
756. [modelAwareRouting](modules/modelAwareRouting.md)
757. [taskDetail](modules/taskDetail.md)
758. [lintRules.test](modules/lintRules.test.md)
759. [pageChrome](modules/pageChrome.md)
760. [renderWithProviders](modules/renderWithProviders.md)
761. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
762. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
763. [BareLayout.test](modules/BareLayout.test.md)
764. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
765. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
766. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
767. [FilterBar.test](modules/FilterBar.test.md)
768. [OverflowMenu.test](modules/OverflowMenu.test.md)
769. [PageLayout.test](modules/PageLayout.test.md)
770. [ViewSwitch.test](modules/ViewSwitch.test.md)
771. [LandingPage.test](modules/LandingPage.test.md)
772. [renderWithProviders.test](modules/renderWithProviders.test.md)
773. [routeRegistry](modules/routeRegistry.md)
774. [setup](modules/setup.md)
775. [types_agent](modules/types_agent.md)
776. [analyticsScope](modules/analyticsScope.md)
777. [types_calendar](modules/types_calendar.md)
778. [deliveryMetrics](modules/deliveryMetrics.md)
779. [emailSettings](modules/emailSettings.md)
780. [executionUsage](modules/executionUsage.md)
781. [types_gantt](modules/types_gantt.md)
782. [types_github](modules/types_github.md)
783. [types_iteration](modules/types_iteration.md)
784. [types_label](modules/types_label.md)
785. [outboundWebhook](modules/outboundWebhook.md)
786. [types_project](modules/types_project.md)
787. [types_release](modules/types_release.md)
788. [requestSource](modules/requestSource.md)
789. [savedView](modules/savedView.md)
790. [schedulingRules](modules/schedulingRules.md)
791. [EffortModifierCard](modules/EffortModifierCard.md)
792. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
793. [SchedulingPassCard](modules/SchedulingPassCard.md)
794. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
795. [systemSettings](modules/systemSettings.md)
796. [types_task](modules/types_task.md)
797. [types_team](modules/types_team.md)
798. [types_template](modules/types_template.md)
799. [types_triage](modules/types_triage.md)
800. [workMetrics](modules/workMetrics.md)
801. [agentAccess](modules/agentAccess.md)
802. [useAgentAccess](modules/useAgentAccess.md)
803. [apiError](modules/apiError.md)
804. [QueryState](modules/QueryState.md)
805. [taskEditorContract](modules/taskEditorContract.md)
806. [TaskBriefEditor](modules/TaskBriefEditor.md)
807. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
808. [TriageDraftPreview](modules/TriageDraftPreview.md)
809. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
810. [mutationFeedback.test](modules/mutationFeedback.test.md)
811. [adminAccess](modules/adminAccess.md)
812. [OperatorIdentityNotice](modules/OperatorIdentityNotice.md)
813. [useAdminAccess](modules/useAdminAccess.md)
814. [api](modules/api.md)
815. [identityService](modules/identityService.md)
816. [NativeConnectionPage](modules/NativeConnectionPage.md)
817. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
818. [adminAccessService](modules/adminAccessService.md)
819. [AdminAccessPanel](modules/AdminAccessPanel.md)
820. [AdminAccessGate](modules/AdminAccessGate.md)
821. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
822. [agentService](modules/agentService.md)
823. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
824. [useWaitingAgents](modules/useWaitingAgents.md)
825. [agentService.test](modules/agentService.test.md)
826. [deliveryMetricsService](modules/deliveryMetricsService.md)
827. [discussionService](modules/discussionService.md)
828. [emailSettingsService](modules/emailSettingsService.md)
829. [executionUsageService](modules/executionUsageService.md)
830. [ganttService](modules/ganttService.md)
831. [githubService](modules/githubService.md)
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
865. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
866. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
867. [CreateProjectModal](modules/CreateProjectModal.md)
868. [FirstRunLanding](modules/FirstRunLanding.md)
869. [useFirstRunProgress](modules/useFirstRunProgress.md)
870. [useGetStarted](modules/useGetStarted.md)
871. [useNextSetupAction](modules/useNextSetupAction.md)
872. [NextStepEmptyState](modules/NextStepEmptyState.md)
873. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
874. [releaseService](modules/releaseService.md)
875. [requestSourceService](modules/requestSourceService.md)
876. [savedViewService](modules/savedViewService.md)
877. [schedulingRulesService](modules/schedulingRulesService.md)
878. [sessionService](modules/sessionService.md)
879. [snapshotService](modules/snapshotService.md)
880. [snapshotVersions.test](modules/snapshotVersions.test.md)
881. [systemSettingsService](modules/systemSettingsService.md)
882. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
883. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
884. [taskService](modules/taskService.md)
885. [DeliveryDependencies](modules/DeliveryDependencies.md)
886. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
887. [ImportTasksModal](modules/ImportTasksModal.md)
888. [MetricCount](modules/MetricCount.md)
889. [TaskContextSummary](modules/TaskContextSummary.md)
890. [TaskDependencySelector](modules/TaskDependencySelector.md)
891. [TaskMergeDialog](modules/TaskMergeDialog.md)
892. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
893. [TaskPostponeForm](modules/TaskPostponeForm.md)
894. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
895. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
896. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
897. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
898. [useAgentRowFacts](modules/useAgentRowFacts.md)
899. [useTaskReviewer](modules/useTaskReviewer.md)
900. [TaskReviewer](modules/TaskReviewer.md)
901. [TriageActionModal](modules/TriageActionModal.md)
902. [overviewBacklog](modules/overviewBacklog.md)
903. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
904. [teamService](modules/teamService.md)
905. [TeamForm](modules/TeamForm.md)
906. [TeamForm.test](modules/TeamForm.test.md)
907. [capacityMutations](modules/capacityMutations.md)
908. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
909. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
910. [GanttBarInputs](modules/GanttBarInputs.md)
911. [AssigneePicker](modules/AssigneePicker.md)
912. [useTaskRowEdits](modules/useTaskRowEdits.md)
913. [useIterationRowData](modules/useIterationRowData.md)
914. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
915. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
916. [ImportTeamModal](modules/ImportTeamModal.md)
917. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
918. [VacationCsvImport](modules/VacationCsvImport.md)
919. [sampleProject](modules/sampleProject.md)
920. [SampleProjectAction](modules/SampleProjectAction.md)
921. [LocalProfilePicker](modules/LocalProfilePicker.md)
922. [GetStartedPanel](modules/GetStartedPanel.md)
923. [AccountMenu](modules/AccountMenu.md)
924. [UserSessionBadge](modules/UserSessionBadge.md)
925. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
926. [IdentityProvider.test](modules/IdentityProvider.test.md)
927. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
928. [templateService](modules/templateService.md)
929. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
930. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
931. [timeEntryService](modules/timeEntryService.md)
932. [useTimeEntries](modules/useTimeEntries.md)
933. [timeEntryService.test](modules/timeEntryService.test.md)
934. [triageService](modules/triageService.md)
935. [AppSidebar](modules/AppSidebar.md)
936. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
937. [AppSidebar.test](modules/AppSidebar.test.md)
938. [QuickCapture](modules/QuickCapture.md)
939. [QuickCapture.test](modules/QuickCapture.test.md)
940. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
941. [usePlanningReadiness](modules/usePlanningReadiness.md)
942. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
943. [planningScope.test](modules/planningScope.test.md)
944. [workspaceApi](modules/workspaceApi.md)
945. [pageChrome.test](modules/pageChrome.test.md)
946. [apiError.routing.test](modules/apiError.routing.test.md)
947. [copyText](modules/copyText.md)
948. [focusLifecycle](modules/focusLifecycle.md)
949. [focusLifecycle.test](modules/focusLifecycle.test.md)
950. [formatDate](modules/formatDate.md)
951. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
952. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
953. [VacationManager](modules/VacationManager.md)
954. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
955. [IterationForm](modules/IterationForm.md)
956. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
957. [IterationForm.test](modules/IterationForm.test.md)
958. [ScopeBar](modules/ScopeBar.md)
959. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
960. [ScopeBar.test](modules/ScopeBar.test.md)
961. [NotificationsPanel](modules/NotificationsPanel.md)
962. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
963. [PlanShareSection](modules/PlanShareSection.md)
964. [PlanReviewSection](modules/PlanReviewSection.md)
965. [PlanShareSection.test](modules/PlanShareSection.test.md)
966. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
967. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
968. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
969. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
970. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
971. [TaskDiscussion](modules/TaskDiscussion.md)
972. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
973. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
974. [TaskReviewHistory](modules/TaskReviewHistory.md)
975. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
976. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
977. [TimeEntriesReport](modules/TimeEntriesReport.md)
978. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
979. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
980. [ModelCatalog](modules/ModelCatalog.md)
981. [RuntimeIdentity](modules/RuntimeIdentity.md)
982. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
983. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
984. [ConnectionSteps](modules/ConnectionSteps.md)
985. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
986. [TeamProfileManager](modules/TeamProfileManager.md)
987. [TeamDirectory](modules/TeamDirectory.md)
988. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
989. [TriageRow](modules/TriageRow.md)
990. [TriageList](modules/TriageList.md)
991. [TriageList.test](modules/TriageList.test.md)
992. [TriageSuggestions](modules/TriageSuggestions.md)
993. [planEvidence](modules/planEvidence.md)
994. [PlanSharePage](modules/PlanSharePage.md)
995. [PlanSharePage.test](modules/PlanSharePage.test.md)
996. [scopedPageRender.test](modules/scopedPageRender.test.md)
997. [graphLimitError](modules/graphLimitError.md)
998. [modelRouting](modules/modelRouting.md)
999. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
1000. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
1001. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1002. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1003. [modelRouting.test](modules/modelRouting.test.md)
1004. [protectedQueries](modules/protectedQueries.md)
1005. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1006. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1007. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1008. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1009. [AgentAccessPanel](modules/AgentAccessPanel.md)
1010. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1011. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1012. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1013. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1014. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1015. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1016. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1017. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1018. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1019. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1020. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1021. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1022. [usePipeline](modules/usePipeline.md)
1023. [AgentModelAdministration](modules/AgentModelAdministration.md)
1024. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1025. [TeamPage](modules/TeamPage.md)
1026. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1027. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1028. [TeamPage.test](modules/TeamPage.test.md)
1029. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1030. [routingCheck](modules/routingCheck.md)
1031. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1032. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1033. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1034. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1035. [TaskReassign](modules/TaskReassign.md)
1036. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1037. [TaskSelectionBar](modules/TaskSelectionBar.md)
1038. [safeUrl](modules/safeUrl.md)
1039. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1040. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1041. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1042. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1043. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1044. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1045. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1046. [TriageDetailPanel](modules/TriageDetailPanel.md)
1047. [TriageConvertSource](modules/TriageConvertSource.md)
1048. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1049. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1050. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1051. [ContextHelp](modules/ContextHelp.md)
1052. [AppTopNav](modules/AppTopNav.md)
1053. [AppTopNav.test](modules/AppTopNav.test.md)
1054. [ContextHelp.test](modules/ContextHelp.test.md)
1055. [shellViewport.test](modules/shellViewport.test.md)
1056. [AccountMenu.test](modules/AccountMenu.test.md)
1057. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1058. [SettingsPage](modules/SettingsPage.md)
1059. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1060. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1061. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1062. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1063. [taskFilterDefaults](modules/taskFilterDefaults.md)
1064. [TaskFiltersBar](modules/TaskFiltersBar.md)
1065. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1066. [taskViewParams](modules/taskViewParams.md)
1067. [taskViewParams.test](modules/taskViewParams.test.md)
1068. [taskViewState](modules/taskViewState.md)
1069. [savedViewState](modules/savedViewState.md)
1070. [useSavedViewManager](modules/useSavedViewManager.md)
1071. [savedViewState.test](modules/savedViewState.test.md)
1072. [taskFilters](modules/taskFilters.md)
1073. [taskFilters.test](modules/taskFilters.test.md)
1074. [taskState](modules/taskState.md)
1075. [ReleaseForm](modules/ReleaseForm.md)
1076. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1077. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1078. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1079. [StatusChangeControl](modules/StatusChangeControl.md)
1080. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1081. [TaskWorkPanel](modules/TaskWorkPanel.md)
1082. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1083. [TaskPostponement.test](modules/TaskPostponement.test.md)
1084. [TaskReadView](modules/TaskReadView.md)
1085. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1086. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1087. [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md)
1088. [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md)
1089. [TaskReadView.test](modules/TaskReadView.test.md)
1090. [TaskReassign.test](modules/TaskReassign.test.md)
1091. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1092. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1093. [taskSearchResults](modules/taskSearchResults.md)
1094. [CommandMenu](modules/CommandMenu.md)
1095. [AppShell](modules/AppShell.md)
1096. [App](modules/App.md)
1097. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1098. [AppShell.test](modules/AppShell.test.md)
1099. [CommandMenu.test](modules/CommandMenu.test.md)
1100. [taskStateChip](modules/taskStateChip.md)
1101. [KanbanCard](modules/KanbanCard.md)
1102. [KanbanColumn](modules/KanbanColumn.md)
1103. [KanbanColumn.test](modules/KanbanColumn.test.md)
1104. [TaskRow](modules/TaskRow.md)
1105. [StoppedWork.test](modules/StoppedWork.test.md)
1106. [TaskRow.test](modules/TaskRow.test.md)
1107. [src_main](modules/src_main.md)
1108. [SettingsPage.test](modules/SettingsPage.test.md)
1109. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1110. [teamMemberLabels](modules/teamMemberLabels.md)
1111. [InitiativeForm](modules/InitiativeForm.md)
1112. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1113. [RoadmapView](modules/RoadmapView.md)
1114. [RoadmapView.test](modules/RoadmapView.test.md)
1115. [sampleProject.test](modules/sampleProject.test.md)
1116. [templateDefaults](modules/templateDefaults.md)
1117. [ProjectForm](modules/ProjectForm.md)
1118. [ProjectForm.test](modules/ProjectForm.test.md)
1119. [TaskForm](modules/TaskForm.md)
1120. [AssigneePicker.test](modules/AssigneePicker.test.md)
1121. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1122. [BacklogPanel](modules/BacklogPanel.md)
1123. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1124. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1125. [TaskEditDrawer](modules/TaskEditDrawer.md)
1126. [GanttChart](modules/GanttChart.md)
1127. [GanttChart.test](modules/GanttChart.test.md)
1128. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1129. [ProjectTaskTree](modules/ProjectTaskTree.md)
1130. [ProjectTasksTab](modules/ProjectTasksTab.md)
1131. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1132. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1133. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1134. [TaskForm.test](modules/TaskForm.test.md)
1135. [TaskFormSections.test](modules/TaskFormSections.test.md)
1136. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1137. [GanttPage](modules/GanttPage.md)
1138. [GanttPage.test](modules/GanttPage.test.md)
1139. [MyWorkPage](modules/MyWorkPage.md)
1140. [MyWorkPage.test](modules/MyWorkPage.test.md)
1141. [TriagePage](modules/TriagePage.md)
1142. [TriagePage.test](modules/TriagePage.test.md)
1143. [ganttChrome.test](modules/ganttChrome.test.md)
1144. [visibleWork](modules/visibleWork.md)
1145. [KanbanBoard](modules/KanbanBoard.md)
1146. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1147. [KanbanBoard.test](modules/KanbanBoard.test.md)
1148. [TaskList](modules/TaskList.md)
1149. [TaskList.test](modules/TaskList.test.md)
1150. [overviewSignals](modules/overviewSignals.md)
1151. [PipelineView](modules/PipelineView.md)
1152. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1153. [overviewSignals.test](modules/overviewSignals.test.md)
1154. [TasksPage](modules/TasksPage.md)
1155. [backlogScope.test](modules/backlogScope.test.md)
1156. [TasksPage.board.test](modules/TasksPage.board.test.md)
1157. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1158. [TasksPage.test](modules/TasksPage.test.md)
1159. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1160. [visibleWork.test](modules/visibleWork.test.md)
1161. [workNumbers](modules/workNumbers.md)
1162. [OnTrackSummary](modules/OnTrackSummary.md)
1163. [StatusDistribution](modules/StatusDistribution.md)
1164. [IterationOutlook.test](modules/IterationOutlook.test.md)
1165. [CapacityTable](modules/CapacityTable.md)
1166. [TeamList](modules/TeamList.md)
1167. [CapacitySection](modules/CapacitySection.md)
1168. [CapacitySection.test](modules/CapacitySection.test.md)
1169. [IterationCapacityLine](modules/IterationCapacityLine.md)
1170. [TeamList.test](modules/TeamList.test.md)
1171. [IterationList](modules/IterationList.md)
1172. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1173. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1174. [PlanBlockersSection](modules/PlanBlockersSection.md)
1175. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1176. [PlanScheduleSection](modules/PlanScheduleSection.md)
1177. [PlanWorkSection](modules/PlanWorkSection.md)
1178. [projectDetailShared](modules/projectDetailShared.md)
1179. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1180. [MilestonesSection](modules/MilestonesSection.md)
1181. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1182. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1183. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1184. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1185. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1186. [WorkMetricsLine](modules/WorkMetricsLine.md)
1187. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1188. [MetricCount.test](modules/MetricCount.test.md)
1189. [planningLinks.test](modules/planningLinks.test.md)
1190. [AnalyticsPage](modules/AnalyticsPage.md)
1191. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1192. [scopedPages.test](modules/scopedPages.test.md)
1193. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1194. [OverviewPage](modules/OverviewPage.md)
1195. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1196. [OverviewPage.test](modules/OverviewPage.test.md)
1197. [PlanPage](modules/PlanPage.md)
1198. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1199. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1200. [PlanIterations.test](modules/PlanIterations.test.md)
1201. [PlanPage.test](modules/PlanPage.test.md)
1202. [ProjectDetailPage](modules/ProjectDetailPage.md)
1203. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1204. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1205. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1206. [ProjectsPage](modules/ProjectsPage.md)
1207. [ProjectsPage.test](modules/ProjectsPage.test.md)
1208. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1209. [vite.config](modules/vite.config.md)
1210. [vitest.config](modules/vitest.config.md)
1211. [create_agent_actor](modules/create_agent_actor.md)
1212. [generate_workchord_keys](modules/generate_workchord_keys.md)
1213. [setup_agent_team](modules/setup_agent_team.md)
1214. [build_agent_skills](modules/build_agent_skills.md)
1215. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1216. [android_qualification](modules/android_qualification.md)
1217. [android_web_peer](modules/android_web_peer.md)
1218. [apt_runtime](modules/apt_runtime.md)
1219. [browser_performance](modules/browser_performance.md)
1220. [browser_planning_inputs](modules/browser_planning_inputs.md)
1221. [browser_worker](modules/browser_worker.md)
1222. [browser_managed_work](modules/browser_managed_work.md)
1223. [browser_write_readback](modules/browser_write_readback.md)
1224. [check_markdown_links](modules/check_markdown_links.md)
1225. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1226. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1227. [ci_runtime](modules/ci_runtime.md)
1228. [classify_change_scope](modules/classify_change_scope.md)
1229. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1230. [postgres_runtime](modules/postgres_runtime.md)
1231. [qualify_iteration_job](modules/qualify_iteration_job.md)
1232. [run_android_checks](modules/run_android_checks.md)
1233. [run_disposable_checks](modules/run_disposable_checks.md)
1234. [select_backend_tests](modules/select_backend_tests.md)
1235. [serve_disposable_api](modules/serve_disposable_api.md)
1236. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1237. [test_apt_runtime](modules/test_apt_runtime.md)
1238. [test_check_markdown_links](modules/test_check_markdown_links.md)
1239. [test_ci_runtime](modules/test_ci_runtime.md)
1240. [test_classify_change_scope](modules/test_classify_change_scope.md)
1241. [test_database_shards](modules/test_database_shards.md)
1242. [test_native_runtimes](modules/test_native_runtimes.md)
1243. [test_select_backend_tests](modules/test_select_backend_tests.md)
1244. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1245. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1246. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1247. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1248. [generate_client_contract](modules/generate_client_contract.md)
1249. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1250. [load_common](modules/load_common.md)
1251. [collect](modules/collect.md)
1252. [result](modules/result.md)
1253. [compare](modules/compare.md)
1254. [finalize](modules/finalize.md)
1255. [qualify](modules/qualify.md)
1256. [resilience](modules/resilience.md)
1257. [run](modules/run.md)
1258. [seal](modules/seal.md)
1259. [seed](modules/seed.md)
1260. [source_binding](modules/source_binding.md)
1261. [local_baseline](modules/local_baseline.md)
1262. [service_worksets](modules/service_worksets.md)
1263. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1264. [isolated_rehearsal](modules/isolated_rehearsal.md)
1265. [seed_adoption_env](modules/seed_adoption_env.md)
1266. [write_deployment_record](modules/write_deployment_record.md)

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
| [workQueryFreshness.test](modules/workQueryFreshness.test.md) | `cases = flatMap`, `it.each(cases)` |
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
