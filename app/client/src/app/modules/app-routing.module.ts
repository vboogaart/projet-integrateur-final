import { NgModule } from '@angular/core';
import { Router, RouterModule, Routes } from '@angular/router';
import { HomepageComponent } from '../pages/homepage/homepage.component';
import { __Routes } from '@app/classes/routes';
import { DashboardComponent } from '@app/pages/dashboard/dashboard.component';

const routes: Routes = [
  { path: '', redirectTo: '/home', pathMatch: 'full' },
  { path: __Routes.HOME, component: HomepageComponent },
  { path: __Routes.DASHBOARD, component: DashboardComponent},
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule {
  constructor(private readonly router: Router) { }

  navigate(to: string): void {
    this.router.navigate([to]);
  }
}
